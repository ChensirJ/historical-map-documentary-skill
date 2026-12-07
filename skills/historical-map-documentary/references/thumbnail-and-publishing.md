# Thumbnail & Video Publishing Specification

## 1. Cross-Platform Thumbnail Standard

Most video platforms (YouTube, Vimeo, educational portals) display thumbnails in **16:9** (`1920×1080`), while mobile feeds, embeds, and social cards often center-crop to **4:3** (`1440×1080`).

- **Primary Canvas**: `1920×1080` (`cover_16x9.png`)
- **4:3 Safe Center Zone**: `x = 240..1680`, `y = 0..1080` (`1440×1080`)
- **Strict Safe Margin**: Keep all primary titles, stat cards, tactical badges, and bottom pillar cards within `x = 288..1632` so nothing clips in either 16:9 or 4:3 views.
- **Avoid Bottom-Right Clutter**: Keep the bottom-right corner (`x > 1640, y > 920`) free of critical text so platform duration badges never overlap typography.

## 2. Thumbnail Composition Formula

- **Top Edge**: 6px vivid crimson documentary stripe (`#d42e24`).
- **Right Half**: High-res tactical map with fortified walls/terrain, translucent operational zones, crimson arrows, pulsing hotspots, and 2–3 burgundy callout badges.
- **Left Half**: Smooth multi-pass obsidian gradient curtain fading cleanly into the map (composite each vignette pass separately to avoid harsh horizontal banding).
- **Typography Stack (Left)**:
  1. Burgundy documentary pill (`HISTORICAL MAP DOCUMENTARY` or localized equivalent) + date
  2. Crisp white serif eyebrow
  3. Large gold serif main title (high contrast even at small mobile thumbnail sizes)
  4. Crimson + gold dual horizontal accent rule
  5. Subtitle line
  6. Gold-bordered obsidian stat callout box
- **Bottom Bar**: 3 evenly spaced chapter pillar cards inside `x = 288..1632`.

## 3. Universal Publishing Metadata Checklist

- **Titles**: Prepare 3 variants (editorial documentary, narrative hook, and series-consistent naming).
- **Chapter Timestamps**: Include `MM:SS Chapter Title` starting at `00:00` in the video description (automatically parsed into interactive timeline chapters on YouTube and most modern video players).
- **Closed Captions**: Upload the generated UTF-8 `.srt` subtitle track as closed captions (or translate into multiple language tracks for international reach).
- **Sources & Attribution**: List all historical archives, map references, and public-domain/library photo citations in the description and companion notes.
