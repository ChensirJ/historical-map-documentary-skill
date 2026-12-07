# Visual Design System — Historical Map Documentary

This design system defines the obsidian-navy, antique-gold, and crimson documentary aesthetic inspired by broadcast historical map documentaries.

## 1. Color Tokens

| Role | Hex / RGBA | Usage |
| :--- | :--- | :--- |
| Canvas Background | `#0f131c` | Non-map scene backdrop |
| Top Header | `#121620` | Unified 74px top bar across all scenes |
| HUD Glass Card | `rgba(14, 19, 29, 0.92)` | Floating right panel, bottom subtitle bar, legend |
| Gold Border | `rgba(186, 158, 108, 0.58)` | Card frames, date pill, title rules |
| Active Stage Fill | `#591a16` + `#e8b964` border | Highlighted current phase in right HUD |
| Primary Gold Text | `#f0d79e` / `#f5cb6e` | Songti headings, active dots, key numbers |
| Crimson Accent | `#d42e24` / `#cc2420` | Progress bar, offensive arrows, battle rings |
| Cobalt Defense | `#2a66b4` / `#3a82d4` | Defense zones, dashed perimeters, retreat arrows |
| Parchment Pill | `rgba(246, 238, 220, 0.88)` | Frosted city label pills on map (`#201812` ink) |

## 2. Typography Hierarchy

- **Main Titles / City Titles**: `Songti SC Bold` (`Songti.ttc`), warm parchment gold `#f0d79e`
- **UI Body / Subtitles / Labels**: `STHeiti Medium` / `PingFang SC`, crisp ivory `#f5eedc`
- **Latin Subtitles / Dates**: `Georgia` (`Georgia.ttf`), muted gold `#e6c98e`
- **Indices / Technical**: `Menlo` (`Menlo.ttc`)

## 3. Layout Geometry (1920×1080)

- **Header Bar**: `y = 0..74`, crimson progress bar along `y = 71..75`
- **Map Viewport**: `y = 74..1080` (`1920×1006` full-bleed parchment, soft dark vignette on right `x > 1340` and bottom `y > 810`)
- **Right HUD Card**: `x = 1410..1886`, `y = 104..882` with 3px crimson top bar
- **Bottom-Left Legend Pill**: `x = 34`, `y = 886..926`, dynamically sized to item widths
- **Bottom Subtitle Pill**: `x = 220..1700`, `y = 944..1044` (height 100px), balanced 1–2 lines at 32px

## 4. Cartography Quality Rules

1. **Zero Aspect-Ratio Distortion**: Always scale `2560×1800` base maps uniformly (`scale_x == scale_y`) and pad/extend edges behind floating UI panels rather than stretching to fit a box.
2. **2x Supersampling**: Draw all polylines, Catmull-Rom curves, arrows, rings, and badges on the `2560×1800` canvas before downsampling with `Image.Resampling.LANCZOS`.
3. **Zero Label Collisions**:
   - Place city labels on the opposite side of passing arrows.
   - Render lakes (`玄武湖`, `太湖`) as centered water typography without city dots.
   - Start retreat/advance arrows outside city title text boxes.
   - Keep lowest arrows and labels above `y = 870` (screen coordinates) so the subtitle bar never clips them.
4. **Balanced Wrapping**: Never leave 1–3 character orphan lines in subtitles or right-card bullet points. Split 2-line subtitles near punctuation or midpoint.
