# Bilibili Publishing & Cover Specification

## 1. Dual-Aspect Cover Standard

Bilibili displays covers in **16:9** (player / web homepage / search) and center-crops to **4:3** (mobile feed / dynamic cards / recommendations).

- **Primary Canvas**: `1920×1080` (`封面_16x9_4x3安全区.png`)
- **4:3 Safe Center Zone**: `x = 240..1680`, `y = 0..1080` (`1440×1080`)
- **Strict Margin Inside Safe Zone**: Keep all text, badges, stat cards, and bottom pillar cards within `x = 288..1632`.
- **Export Both**: Always save both the `1920×1080` master and the center-cropped `1440×1080` (`封面_4x3.png`) so the uploader can preview the 4:3 crop directly.

## 2. Cover Composition Formula

- **Top Edge**: 6px vivid crimson documentary stripe (`#d42e24`).
- **Right Half**: High-res tactical map with fortified walls, translucent operational zones, crimson arrows, pulsing hotspots, and 2–3 burgundy callout badges.
- **Left Half**: Smooth multi-pass obsidian gradient curtain fading cleanly into the map (never overwrite horizontal gradients with vertical lines on the same RGBA buffer — composite each vignette pass separately).
- **Typography Stack (Left)**:
  1. Burgundy documentary pill (`历史地图纪实 · MAP DOCUMENTARY`) + gold date
  2. Crisp white Songti eyebrow
  3. Huge gold Songti main title (110–130px)
  4. Crimson + gold dual horizontal accent rule
  5. Subtitle + editorial English line
  6. Gold-bordered obsidian stat callout box
- **Bottom Bar**: 3 evenly spaced chapter pillar cards inside `x = 288..1632`.

## 3. Metadata Checklist for Bilibili

- **Partition**: `知识 → 历史` (or `人文历史`), Type: `自制`
- **Title**: Provide 3 options (documentary restraint, hook-driven, series naming).
- **Tags**: Up to 10 relevant tags (`历史`, `历史地图`, `纪录片`, campaign name, era, etc.).
- **Description**: Concise hook + exact `MM:SS` chapter timestamps (Bilibili auto-converts these into clickable progress bar chapters!) + authoritative archival sources + map simplification disclaimer.
- **Subtitles**: Upload the generated UTF-8-SIG `.srt` file in Bilibili Creator Studio (`字幕管理`) for searchable/toggleable closed captions.
