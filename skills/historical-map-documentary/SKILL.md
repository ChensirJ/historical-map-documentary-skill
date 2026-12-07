---
name: historical-map-documentary
description: >-
  End-to-end production workflow for creating 1080p historical map documentary videos
  (Chinese/bilingual) with vintage parchment topographic maps, 2x supersampled tactical
  animations, obsidian-navy and antique-gold HUD overlays, Edge TTS narration, procedural
  BGM mixing, SRT subtitles, chapter metadata, and Bilibili 16:9 (4:3 safe) covers.
  Use when the user asks to produce, redesign, or render a historical battle/campaign
  map documentary video or Bilibili history explainer.
---

# Historical Map Documentary Video Production

Produce broadcast-grade 1080p historical documentary videos combining animated tactical maps, archival photography, judicial/historical records, neural TTS narration, procedural BGM, balanced subtitles, and Bilibili-ready covers.

## Prerequisites

- **Python 3.10+** with `Pillow` (`PIL`) and `edge-tts`
- **ffmpeg / ffprobe** with `libx264` and `aac`
- **macOS fonts** (or Linux equivalents): `Songti SC` / `Songti.ttc` (serif titles), `STHeiti Medium.ttc` / `PingFang SC` (UI & subtitles), `Georgia.ttf` (Latin subtitles), `Menlo.ttc` (indices/timestamps)

## End-to-End Workflow

### Phase 1: Script, Historical Fact-Check & Asset Gathering

1. Structure the documentary into 5–7 chronological chapters (e.g. Prologue, Prelude, Campaign, Turning Point, Aftermath, Legacy/Trials).
2. Write `scenes.txt` (or `script_data.json`) with verified historical facts, dates, archival photo captions, and authoritative citations (archives, museums, Wikimedia Commons, university libraries).
3. Download high-resolution archival photos (`wall.jpg`, `attack.jpg`, etc.) and record exact archive IDs/URLs for end credits and companion markdown notes.

### Phase 2: Neural Narration & Audio Mastering

1. Run [scripts/generate_tts.py](./scripts/generate_tts.py) using `edge-tts` (recommended voice: `zh-CN-YunjianNeural`, `rate="-4%"`, `pitch="-2Hz"` for solemn documentary tone).
2. Run [scripts/build_audio.py](./scripts/build_audio.py) to:
   - Normalize narration clips and assemble pauses between segments/chapters.
   - Mix subtle procedural documentary background music under narration.
   - Export `master_audio.m4a` and `timeline.json` (exact `start`, `end`, `id`, `caption` per cue).

### Phase 3: Vintage Parchment Base Maps & 2x Supersampled Tactical Overlays

Follow the cartography rules in [references/design-system.md](./references/design-system.md):

1. Prepare high-resolution `2560×1800` parchment topographic base maps (`base_map_4k.png`) with rivers, lakes, hillshade ridges, and subtle graticule.
2. Customize [scripts/tactical_map_template.py](./scripts/tactical_map_template.py):
   - **Never stretch aspect ratios**: scale `2560×1800` uniformly (`1:1` aspect ratio) and seamlessly extend the parchment backdrop to fill `1920×1006` (below the 74px header).
   - **Draw at 2x supersampling (`S = 2`)** directly onto the `2560×1800` canvas before `LANCZOS` downsampling for crisp anti-aliased curves, arrows, and typography.
   - Render translucent red/blue operational control zones (`zone()`), classic alternating black-and-ivory railways (`railway()`), Catmull-Rom eased offensive/retreat arrows (`route()`), concentric battle pulse rings (`city_marker(..., pulse=True)`), frosted parchment city pills, and burgundy/cobalt gold-bordered callout badges (`badge()`).
   - Keep all active geography and arrows cleanly above `y = 870` so nothing is occluded by the bottom subtitle bar.

### Phase 4: Unified Obsidian-Gold HUD & Preview Inspection

Customize [scripts/render_video_template.py](./scripts/render_video_template.py) following [references/design-system.md](./references/design-system.md):

1. **Unified 74px obsidian-navy header** across all scenes (maps, photos, archival records) with crimson accent bar, gold Songti title, chapter label, gold-outlined date pill, and vivid crimson progress bar.
2. **Full-bleed dark-dimmed title card** with centered gold Songti typography flanked by two antique-gold horizontal rules.
3. **Right translucent obsidian HUD card** (`x=1410..1886`) with crimson top rule, burgundy tactical tagline pill, two key facts, and phase cards highlighting the active stage with a gold border (`#e8b964`) and glowing gold dot.
4. **Compact bottom-left legend pill** and **balanced 2-line obsidian subtitle pill** (`wrap_balanced()` prevents 1–3 character orphan lines).
5. **Mandatory Visual Preview Check**:
   ```bash
   python3 render.py --map-preview
   python3 render.py --preview
   ```
   Inspect every generated preview frame before full rendering. Fix any label collision, arrow overlap, or orphan line break first.

### Phase 5: Full Render, Encoding & Integrity Verification

1. Render all 24 fps keyframes, `video.ffconcat`, `chapters.txt`, `*.srt`, and companion citation markdown:
   ```bash
   python3 render.py
   ```
2. Encode 1080p H.264 MP4 with exact audio stream copy and chapter metadata:
   ```bash
   ffmpeg -v error -y -f concat -safe 0 -i video.ffconcat \
     -i master_audio.m4a -i chapters.txt \
     -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 \
     -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -r 24 \
     -c:a copy -movflags +faststart -shortest output.mp4
   ```
3. Run [scripts/verify_video.py](./scripts/verify_video.py) to verify 1080p dimensions, duration, chapter timestamps, AAC stream integrity, and animated map frame deltas. Extract a verification frame from the encoded MP4 and inspect it visually.

### Phase 6: Bilibili Cover & Publishing Package

Follow [references/bilibili-publishing.md](./references/bilibili-publishing.md) and run [scripts/make_cover_template.py](./scripts/make_cover_template.py) to generate:
- `封面_16x9_4x3安全区.png` (`1920×1080` with all critical text and badges strictly inside `x = 240..1680`)
- `封面_4x3.png` (`1440×1080` center-cropped preview)
- Ready-to-paste title options, partition, tags, chapter-timestamped description, and pinned comment.
