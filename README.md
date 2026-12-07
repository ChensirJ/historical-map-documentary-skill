<div align="center">

# Historical Map Documentary Skill

**An Agent Skill for producing broadcast-grade 1080p historical map documentary videos in any language**

English | [简体中文](./README.zh-CN.md)

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-Compatible-d42e24?style=flat-square)](./skills/historical-map-documentary/SKILL.md)
[![Resolution](https://img.shields.io/badge/Output-1080p_24fps_H.264-121620?style=flat-square)](#what-this-skill-covers)
[![Sample Video](https://img.shields.io/badge/Sample_Video-Watch_Demo-00a1d6?style=flat-square)](https://www.bilibili.com/video/BV16AkXzgEfr/)
[![License: MIT](https://img.shields.io/badge/License-MIT-e6b85c?style=flat-square)](#license)

<br />

<a href="https://www.bilibili.com/video/BV16AkXzgEfr/">
  <img src="./assets/cover_16x9.jpg" alt="16:9 Widescreen Documentary Thumbnail with 4:3 Safe Center Zone" width="100%" />
</a>

*Click the cover above to watch the full rendered sample video: [Watch Full 1080p Demo](https://www.bilibili.com/video/BV16AkXzgEfr/)*

</div>

---

## Visual Showcase

| Full-Bleed Atmospheric Title Screen | Regional Campaign Map & Classic Railway |
| :---: | :---: |
| ![Title Screen](./assets/title_screen.jpg) | ![Regional Map](./assets/map_region.jpg) |
| **City Siege Map & Pulsing Battle Rings** | **Retreat Map & Dashed River Crossing** |
| ![City Siege Map](./assets/map_siege.jpg) | ![Retreat Map](./assets/map_retreat.jpg) |
| **Archival Record Highlight Card** | **16:9 Widescreen Thumbnail (4:3 Safe)** |
| ![Archive Summary](./assets/archive_summary.jpg) | ![Thumbnail](./assets/cover_16x9.jpg) |

---

## What This Skill Covers

1. **Historical Script & Citation Pipeline**
   - Chronological chapter structure, verified dates, archival photo attribution, and companion citation markdown.
2. **Multilingual Neural Narration & Audio Mastering**
   - Batch Edge TTS synthesis (supports English e.g. `en-US-AndrewNeural`, Chinese e.g. `zh-CN-YunjianNeural`, or any neural voice) + procedural documentary BGM mixing and exact `timeline.json` cue export.
3. **2x Supersampled Vintage Cartography**
   - Uniform `1:1` aspect-ratio scaling (zero horizontal stretching) with seamless full-bleed parchment canvas extension.
   - Translucent red/blue operational control zones, classic alternating black-and-ivory railways, smooth Catmull-Rom eased offensive/retreat arrows, concentric pulsing battle rings, frosted parchment city pills, and gold-bordered tactical badges.
4. **Unified Obsidian-Navy & Antique-Gold HUD**
   - Full-bleed atmospheric title screen with antique-gold horizontal rules.
   - Unified 74px obsidian header bar across all scenes (maps, archival photos, historical records).
   - Translucent right HUD card with crimson top accent, burgundy tagline pill, and gold-highlighted active stage cards.
   - Compact bottom-left legend pill & balanced 2-line subtitle bar (orphan-free wrapping).
5. **1080p MP4 Encoding & Automated Verification**
   - `ffmpeg` H.264 + AAC stream-copy muxing with chapter markers, UTF-8 `.srt` closed captions, and automated verification of resolution, chapters, audio hash, and animated map motion.
6. **Cross-Platform Thumbnail & Publishing Kit**
   - Dual-export `1920×1080` (4:3 center-safe) and `1440×1080` thumbnails, `00:00` interactive chapter timestamps (YouTube & major video platforms), tags, and citation descriptions.

---

## Installation

### Via `skills` CLI (Antigravity / Claude Code / Codex)

```bash
npx skills add ChensirJ/historical-map-documentary-skill
```

### Manual Installation

Clone this repository and copy `skills/historical-map-documentary` into your skills directory:

- **Antigravity (Global)**: `~/.gemini/config/skills/historical-map-documentary`
- **Workspace (Project-local)**: `.agents/skills/historical-map-documentary`

---

## Repository Structure

```text
.
├── README.md                                   # English documentation
├── README.zh-CN.md                             # 简体中文文档
├── assets/                                     # Rendered visual showcase frames
└── skills/historical-map-documentary/
    ├── SKILL.md                                # Main agent runbook & 6-phase workflow
    ├── references/
    │   ├── design-system.md                    # Color tokens, typography, layout & cartography rules
    │   └── thumbnail-and-publishing.md         # Cross-platform 16:9/4:3 thumbnail & metadata guide
    └── scripts/
        ├── generate_tts.py                     # Edge TTS batch narration synthesizer
        ├── build_audio.py                      # Narration + procedural BGM mixer & timeline builder
        ├── tactical_map_template.py            # 2x supersampled parchment tactical map renderer
        ├── render_video_template.py            # Unified HUD + balanced subtitles + ffconcat/SRT/chapters
        ├── make_cover_template.py              # 16:9 (4:3 center-safe) & 4:3 thumbnail generator
        └── verify_video.py                     # Automated 1080p/chapters/audio/motion verifier
```

## License

MIT
