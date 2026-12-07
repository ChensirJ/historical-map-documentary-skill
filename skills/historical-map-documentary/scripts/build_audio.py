#!/usr/bin/env python3
"""
Builds master_audio.wav (44.1kHz stereo) and timeline.json from voice/*.wav clips,
mixing normalized Mandarin narration with an original synthesized cinematic documentary soundtrack.
"""
import array
import json
import math
import os
import subprocess
import wave

BASE = os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = os.path.join(BASE, "voice_neural")
SR = 44100


def read_mono_wav(path):
    with wave.open(path, "rb") as wf:
        n = wf.getnframes()
        raw = wf.readframes(n)
        samples = array.array("h")
        samples.frombytes(raw)
        return samples


def trim_silence(samples, thresh=220, pad_samples=3500):
    n = len(samples)
    start = 0
    while start < n and abs(samples[start]) < thresh:
        start += 1
    end = n - 1
    while end > start and abs(samples[end]) < thresh:
        end -= 1
    start = max(0, start - pad_samples)
    end = min(n, end + pad_samples)
    if end <= start:
        return samples
    return samples[start:end]


def synthesize_cinematic_bgm(total_sec, act_spans, transitions):
    """
    Generates a warm, dignified historical documentary score in D minor:
    - Lush multi-harmonic slow-attack string ensemble (filtered gently so warm & non-fatiguing)
    - Deep resonant contrabass / cello foundation
    - Soft cinematic timpani heartbeat during active campaign chapters (liaoshen, huaihai, pingjin)
    - Subtle warm chime / resonant swell on act transitions & Beiping peaceful liberation
    """
    n_total = int(math.ceil(total_sec * SR))
    left = [0.0] * n_total
    right = [0.0] * n_total

    # Chord progression in D minor (bar = 4.0 seconds)
    # Dm -> Bb -> C -> Am -> Dm -> Gm -> Bb -> A7sus4/A
    chords = [
        (73.42, [146.83, 220.00, 293.66, 349.23, 440.00]),  # Dm
        (58.27, [116.54, 174.61, 233.08, 293.66, 349.23]),  # Bb
        (65.41, [130.81, 196.00, 261.63, 329.63, 392.00]),  # C
        (55.00, [110.00, 164.81, 220.00, 261.63, 329.63]),  # Am
        (73.42, [146.83, 220.00, 293.66, 349.23, 440.00]),  # Dm
        (98.00, [196.00, 233.08, 293.66, 392.00, 466.16]),  # Gm
        (58.27, [116.54, 174.61, 233.08, 293.66, 349.23]),  # Bb
        (55.00, [110.00, 164.81, 220.00, 277.18, 329.63]),  # A
    ]
    bar_sec = 4.0
    two_pi = 2.0 * math.pi

    # Render chord pad block-by-block for speed in pure Python
    num_bars = int(math.ceil(total_sec / bar_sec))
    for b in range(num_bars):
        t_start = b * bar_sec
        t_end = min(total_sec, (b + 1) * bar_sec)
        i0 = int(t_start * SR)
        i1 = min(n_total, int(t_end * SR))
        bass_f, notes = chords[b % len(chords)]

        # Determine dramatic intensity based on current act
        mid_t = 0.5 * (t_start + t_end)
        in_campaign = False
        in_outro = False
        for act_name, (a0, a1) in act_spans.items():
            if a0 <= mid_t <= a1:
                if act_name in ("liaoshen", "huaihai", "pingjin"):
                    in_campaign = True
                elif act_name == "outro":
                    in_outro = True

        # Precompute angular velocities
        wb = two_pi * bass_f / SR
        w_notes_l = [two_pi * f * 0.9985 / SR for f in notes]
        w_notes_r = [two_pi * f * 1.0015 / SR for f in notes]
        n_len = i1 - i0
        inv_fade = 1.0 / (0.65 * SR)

        # Warm cello/string additive blend (fundamental + soft 2nd & 3rd harmonics)
        for idx in range(n_len):
            i = i0 + idx
            # Crossfade envelope at bar edges
            env = 1.0
            if idx < 0.65 * SR:
                env = 0.5 - 0.5 * math.cos(math.pi * idx * inv_fade)
            elif (n_len - idx) < 0.65 * SR:
                env = 0.5 - 0.5 * math.cos(math.pi * (n_len - idx) * inv_fade)

            # Subtle slow breathing LFO
            lfo = 0.90 + 0.10 * math.sin(two_pi * 0.18 * (i / SR))
            g = env * lfo * (1.15 if in_outro else 1.0)

            # Bass cello
            pb = wb * i
            bass_val = 0.24 * math.sin(pb) + 0.08 * math.sin(2.0 * pb) + 0.03 * math.sin(3.0 * pb)

            # Ensemble strings
            sl = bass_val
            sr = bass_val
            for k in range(len(notes)):
                pl = w_notes_l[k] * i + k * 0.7
                pr = w_notes_r[k] * i + k * 1.1
                amp = 0.085 if k < 3 else 0.055
                sl += amp * (math.sin(pl) + 0.30 * math.sin(2.0 * pl) + 0.08 * math.sin(3.0 * pl))
                sr += amp * (math.sin(pr) + 0.30 * math.sin(2.0 * pr) + 0.08 * math.sin(3.0 * pr))

            left[i] += sl * g
            right[i] += sr * g

        # Soft solemn documentary timpani pulse on beats 0 and 2 during campaigns
        if in_campaign:
            for beat_offset in (0.0, 2.0):
                hit_i = i0 + int(beat_offset * SR)
                hit_len = int(0.85 * SR)
                f0 = bass_f * 1.0 if beat_offset == 0.0 else bass_f * 1.5
                for k in range(hit_len):
                    pos = hit_i + k
                    if pos >= n_total:
                        break
                    tk = k / SR
                    # Pitch drop + smooth decay like a real orchestral timpani
                    freq = f0 * (1.0 + 0.18 * math.exp(-tk * 28.0))
                    amp = 0.18 * (1.0 - math.exp(-tk * 160.0)) * math.exp(-tk * 4.2)
                    val = amp * math.sin(two_pi * freq * tk)
                    left[pos] += val
                    right[pos] += val

    # Tasteful warm brass/bell swell at act transitions
    for tr_t in transitions:
        start_i = int(tr_t * SR)
        dur_i = int(1.6 * SR)
        for k in range(dur_i):
            pos = start_i + k
            if pos >= n_total:
                break
            tk = k / SR
            env = (1.0 - math.exp(-tk * 12.0)) * math.exp(-tk * 2.2)
            # D4 + A4 + D5 warm bell shimmer + low boom
            s = (
                0.14 * math.sin(two_pi * 73.42 * tk) * math.exp(-tk * 2.0)
                + 0.05 * math.sin(two_pi * 293.66 * tk)
                + 0.035 * math.sin(two_pi * 440.00 * tk)
                + 0.02 * math.sin(two_pi * 587.33 * tk)
            ) * env
            left[pos] += s
            right[pos] += s

    # Gentle 1-pole lowpass filter (~1800Hz) for silky cinematic warmth + fade in/out
    alpha = 0.24
    yl = 0.0
    yr = 0.0
    fade_in = int(1.5 * SR)
    fade_out = int(2.8 * SR)
    for i in range(n_total):
        yl += alpha * (left[i] - yl)
        yr += alpha * (right[i] - yr)
        env = 1.0
        if i < fade_in:
            env = i / fade_in
        elif i > n_total - fade_out:
            env = max(0.0, (n_total - i) / fade_out)
        left[i] = yl * env
        right[i] = yr * env

    return left, right


def main():
    with open(os.path.join(BASE, "script_data.json"), "r", encoding="utf-8") as f:
        script = json.load(f)

    segments_out = []
    voice_clips = []
    cursor = 0.0

    for seg in script["segments"]:
        wav_path = os.path.join(VOICE_DIR, f"{seg['id']}.wav")
        raw = read_mono_wav(wav_path)
        trimmed = trim_silence(raw)
        dur = len(trimmed) / SR

        cursor += seg.get("pauseBefore", 0.3)
        start_t = round(cursor, 3)
        end_t = round(cursor + dur, 3)
        cursor = end_t + seg.get("pauseAfter", 0.35)

        segments_out.append({
            "id": seg["id"],
            "act": seg["act"],
            "start": start_t,
            "end": end_t,
            "duration": round(dur, 3),
            "caption": seg["caption"],
            "captionEn": seg.get("captionEn", ""),
            "spoken": seg["spoken"],
        })
        voice_clips.append((start_t, trimmed))

    total_duration = round(cursor + 9.0, 2)

    # Compute act time ranges
    acts = {}
    act_order = []
    for s in segments_out:
        a = s["act"]
        if a not in acts:
            acts[a] = [s["start"], s["end"]]
            act_order.append(a)
        else:
            acts[a][1] = s["end"]

    # Expand act ranges cleanly so there are no gaps between acts
    act_spans = {}
    transitions = []
    for idx, a in enumerate(act_order):
        a_start = 0.0 if idx == 0 else round(0.5 * (acts[act_order[idx - 1]][1] + acts[a][0]), 3)
        a_end = total_duration if idx == len(act_order) - 1 else round(0.5 * (acts[a][1] + acts[act_order[idx + 1]][0]), 3)
        act_spans[a] = [a_start, a_end]
        if idx > 0:
            transitions.append(a_start)

    timeline = {
        "fps": 30,
        "width": 1920,
        "height": 1080,
        "totalDuration": total_duration,
        "totalFrames": int(math.ceil(total_duration * 30)),
        "acts": act_spans,
        "segments": segments_out,
    }
    timeline_path = os.path.join(BASE, "timeline.json")
    with open(timeline_path, "w", encoding="utf-8") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)
    print(f"Wrote timeline.json: totalDuration={total_duration:.2f}s ({timeline['totalFrames']} frames)")
    for a, span in act_spans.items():
        print(f"  Act {a:10s}: {span[0]:6.2f}s -> {span[1]:6.2f}s ({span[1]-span[0]:.1f}s)")

    # Build voice buffer + smooth speech-activity envelope for BGM ducking
    n_total = int(math.ceil(total_duration * SR))
    voice_buf = [0.0] * n_total
    speech_mask = [0.0] * n_total

    for start_t, samples in voice_clips:
        peak = max((abs(x) for x in samples), default=1)
        scale = 0.82 / max(peak, 1)
        i0 = int(start_t * SR)
        for k, s in enumerate(samples):
            pos = i0 + k
            if pos < n_total:
                voice_buf[pos] = s * scale
                speech_mask[pos] = 1.0

    # Smooth ducking envelope (duck BGM to 0.20 during speech, swell to 0.42 in pauses)
    duck = [0.42] * n_total
    cur_d = 0.42
    att = 0.0005
    rel = 0.00012
    for i in range(n_total):
        target = 0.18 if speech_mask[i] > 0.5 else 0.40
        if target < cur_d:
            cur_d += (target - cur_d) * att * 4.0
        else:
            cur_d += (target - cur_d) * rel
        duck[i] = cur_d

    print("Synthesizing cinematic historical orchestral score...")
    bgm_l, bgm_r = synthesize_cinematic_bgm(total_duration, act_spans, transitions)

    print("Mixing narration + soundtrack -> master_audio.wav...")
    out_pcm = array.array("h")
    out_pcm.extend([0] * (n_total * 2))
    for i in range(n_total):
        v = voice_buf[i]
        d = duck[i]
        sl = v + bgm_l[i] * d
        sr = v + bgm_r[i] * d
        # Soft limiter
        sl = math.tanh(sl * 1.05) * 31800.0
        sr = math.tanh(sr * 1.05) * 31800.0
        out_pcm[2 * i] = int(sl)
        out_pcm[2 * i + 1] = int(sr)

    wav_out = os.path.join(BASE, "master_audio.wav")
    with wave.open(wav_out, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(out_pcm.tobytes())

    m4a_out = os.path.join(BASE, "master_audio.m4a")
    subprocess.run(
        ["afconvert", "-f", "mp4f", "-d", "aac", "-b", "192000", wav_out, m4a_out],
        check=True,
    )
    print(f"Done! master_audio.m4a = {os.path.getsize(m4a_out) // 1024} KB")


if __name__ == "__main__":
    main()
