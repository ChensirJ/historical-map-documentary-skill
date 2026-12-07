# historical-map-documentary-skill

An Agent Skill for producing broadcast-grade **1080p Historical Map Documentary Videos** — complete with vintage parchment topographic maps, 2x supersampled tactical animations, obsidian-navy & antique-gold HUD overlays, Edge TTS narration, procedural BGM mixing, balanced subtitles, chapter metadata, and Bilibili 16:9 (4:3 safe) covers.

## What This Skill Covers

1. **Historical Script & Citation Pipeline**: Chronological chapter structure, archival photo attribution, and companion source notes.
2. **Neural Narration & Mastering**: Batch Edge TTS synthesis (`zh-CN-YunjianNeural`) + procedural documentary BGM mixing and exact `timeline.json` generation.
3. **2x Supersampled Tactical Cartography**:
   - Aspect-ratio-preserving full-bleed parchment maps (zero stretching)
   - Translucent red/blue operational control zones
   - Classic alternating black-and-ivory cartographic railways
   - Smooth Catmull-Rom animated offensive/retreat arrows
   - Concentric pulsing battle rings, frosted parchment city pills, and gold-bordered tactical badges
4. **Unified Obsidian-Gold Documentary HUD**:
   - Full-bleed atmospheric title screen with antique-gold rules
   - Unified 74px obsidian header bar across all scenes
   - Translucent right HUD card with active stage gold highlighting
   - Compact bottom-left legend pill & balanced 2-line subtitle bar (orphan-free wrapping)
5. **1080p MP4 Encoding & Verification**: `ffmpeg` H.264 + AAC stream-copy muxing with chapter markers and automated integrity verification.
6. **Bilibili Cover & Publishing Kit**: `1920×1080` (with strict 4:3 safe center zone) + `1440×1080` covers, chapter-timestamped descriptions, tags, and SRT subtitles.

## Installation

### Antigravity / Claude Code / Codex (via `skills` CLI)

```bash
npx skills add ChensirJ/historical-map-documentary-skill
```

### Manual Installation

Clone this repository and copy `skills/historical-map-documentary` into your global or workspace skills directory:

- **Antigravity (Global)**: `~/.gemini/config/skills/historical-map-documentary`
- **Workspace (Project-local)**: `.agents/skills/historical-map-documentary`

## Repository Structure

```text
skills/historical-map-documentary/
├── SKILL.md                            # Main agent runbook & workflow
├── references/
│   ├── design-system.md                # Color tokens, typography, layout & cartography rules
│   └── bilibili-publishing.md          # Bilibili 16:9/4:3 cover spec & metadata checklist
└── scripts/
    ├── generate_tts.py                 # Edge TTS batch narration synthesizer
    ├── build_audio.py                  # Narration + procedural BGM mixer & timeline builder
    ├── tactical_map_template.py        # 2x supersampled parchment tactical map renderer
    ├── render_video_template.py        # Unified HUD + balanced subtitles + ffconcat/SRT/chapters
    ├── make_cover_template.py          # Bilibili 16:9 (4:3 safe) & 4:3 cover generator
    └── verify_video.py                 # Automated 1080p/chapters/audio/motion verifier
```

## License

MIT
