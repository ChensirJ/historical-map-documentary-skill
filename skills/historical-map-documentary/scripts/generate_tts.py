#!/usr/bin/env python3
import asyncio
import json
import os
import subprocess
import sys
import edge_tts

BASE = os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = os.path.join(BASE, "voice_neural")
os.makedirs(VOICE_DIR, exist_ok=True)


async def synth_one(seg, voice, rate, pitch):
    sid = seg["id"]
    mp3_path = os.path.join(VOICE_DIR, f"{sid}.mp3")
    wav_path = os.path.join(VOICE_DIR, f"{sid}.wav")
    comm = edge_tts.Communicate(seg["spoken"], voice=voice, rate=rate, pitch=pitch)
    await comm.save(mp3_path)
    subprocess.run(
        ["afconvert", "-f", "WAVE", "-d", "LEI16@44100", "-c", "1", mp3_path, wav_path],
        check=True,
    )
    size = os.path.getsize(wav_path)
    if size < 15000:
        raise RuntimeError(f"{sid}.wav unexpectedly small ({size} bytes)")
    print(f"Synthesized {sid}.wav ({size // 1024} KB)", flush=True)


async def main():
    with open(os.path.join(BASE, "script_data.json"), "r", encoding="utf-8") as f:
        data = json.load(f)

    voice = data.get("voice", "zh-CN-YunjianNeural")
    rate = data.get("rate", "-4%")
    pitch = data.get("pitch", "-2Hz")
    print(f"Using neural voice: {voice} (rate={rate}, pitch={pitch})", flush=True)

    # Run in small concurrent batches for fast, polite synthesis
    sem = asyncio.Semaphore(3)

    async def bounded(seg):
        async with sem:
            existing = os.path.join(VOICE_DIR, seg["id"] + ".wav")
            if os.path.isfile(existing) and os.path.getsize(existing) > 15000:
                return
            for attempt in range(8):
                try:
                    await synth_one(seg, voice, rate, pitch)
                    return
                except Exception as exc:
                    if attempt == 7:
                        raise
                    print(f"{seg['id']}: retrying after {type(exc).__name__}", flush=True)
                    await asyncio.sleep(min(8, (attempt + 1) * 1.1))

    results = await asyncio.gather(*(bounded(s) for s in data["segments"]), return_exceptions=True)
    errors = [result for result in results if isinstance(result, Exception)]
    if errors:
        raise RuntimeError(f"{len(errors)} segments failed") from errors[0]
    print("All neural TTS clips generated successfully!", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
