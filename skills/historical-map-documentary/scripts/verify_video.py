#!/usr/bin/env python3
"""Verify rendered 1080p historical documentary MP4: resolution, chapters, audio stream, and map motion."""
import argparse
import json
import subprocess
from pathlib import Path


def probe(path: Path) -> dict:
    out = subprocess.check_output([
        'ffprobe', '-v', 'error',
        '-show_streams', '-show_chapters', '-show_format',
        '-of', 'json', str(path),
    ])
    return json.loads(out)


def audio_hash(path: Path) -> bytes:
    return subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', str(path),
        '-map', '0:a:0', '-c', 'copy', '-f', 'hash', '-hash', 'sha256', '-',
    ]).strip()


def frame_hash(path: Path, timestamp: float) -> bytes:
    return subprocess.check_output([
        'ffmpeg', '-v', 'error', '-ss', str(timestamp), '-i', str(path),
        '-frames:v', '1', '-f', 'hash', '-hash', 'sha256', '-',
    ]).strip()


def main():
    parser = argparse.ArgumentParser(description='Verify rendered 1080p documentary MP4.')
    parser.add_argument('video', type=Path, help='Path to candidate MP4 video')
    parser.add_argument('--reference', type=Path, default=None, help='Optional previous MP4 to compare audio/chapters')
    parser.add_argument('--motion-pairs', nargs='*', default=[], help='Timestamp pairs t1:t2 expected to differ')
    args = parser.parse_args()

    info = probe(args.video)
    vstream = next(s for s in info['streams'] if s['codec_type'] == 'video')
    assert vstream['width'] == 1920 and vstream['height'] == 1080, f"Expected 1920x1080, got {vstream['width']}x{vstream['height']}"
    print(f"Video: {vstream['width']}x{vstream['height']} ({vstream['codec_name']}), duration={float(info['format']['duration']):.2f}s, chapters={len(info.get('chapters', []))}")

    if args.reference and args.reference.exists():
        ref = probe(args.reference)
        assert len(info['chapters']) == len(ref['chapters']), 'Chapter count mismatch'
        for a, b in zip(info['chapters'], ref['chapters']):
            assert abs(float(a['start_time']) - float(b['start_time'])) < 0.01, f"Chapter mismatch: {a} vs {b}"
        assert abs(float(info['format']['duration']) - float(ref['format']['duration'])) < 0.1, 'Duration mismatch'
        assert audio_hash(args.video) == audio_hash(args.reference), 'AAC audio packet hash mismatch'
        print('Reference match: chapters, duration, and AAC audio packets verified identical.')

    for pair in args.motion_pairs:
        t1, t2 = (float(x) for x in pair.split(':'))
        assert frame_hash(args.video, t1) != frame_hash(args.video, t2), f'No visual change between {t1}s and {t2}s'
        print(f'Motion verified between {t1}s and {t2}s.')

    print('ALL VERIFICATION CHECKS PASSED.')


if __name__ == '__main__':
    main()
