# Design System — Jike Year-in-Review ("即刻 YYYY BEST NINE")

This reference distills the visual grammar for producing warm, human, non-AI-looking 9-card Jike annual summaries.

## 1. Canvas & Safe Areas

| Preset | Logical Viewport | Scale | Output Pixels | Best For |
| :--- | :--- | :--- | :--- | :--- |
| `jike_optimal` (default) | `400 × 680` | `3x` | `1200 × 2040` | **Best for Jike**: clears Dynamic Island in full-screen view + clean 1:1 center crop in 9-grid feed |
| `iphone17pro` | `402 × 874` | `3x` | `1206 × 2622` | Lock-screen wallpaper only (gets bottom-clipped in Jike full-screen) |
| `vertical916` | `360 × 640` | `3x` | `1080 × 1920` | Universal full-screen vertical Story |
| `portrait34` | `360 × 480` | `3x` | `1080 × 1440` | Xiaohongshu carousel |
| `square11` | `360 × 360` | `3x` | `1080 × 1080` | Tight 3×3 uncropped grid preview |

- **1:1 Feed Thumbnail Safe Zone (on `400 × 680`)**:
  - Top header & title zone: `y = 0 ~ 134px` (must finish cleanly above `y = 140px`).
  - **Center `1:1` square (`y = 140 ~ 540px`, `400 × 400`)**: hero flat illustration + organic masked photos live completely inside here — **zero text crossing `y = 140` or `y = 540`** so Jike's 9-grid thumbnails never show sliced half-lines!
  - Bottom quote & QR zone: `y = 546 ~ 680px` (compact, human copy + `@Nickname` + `44×44px` QR).

## 2. Typography (Strictly Sans-Serif)

- **Font stack**: `"PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Helvetica Neue", sans-serif`
- **NEVER** use Songti / serif fonts.
- **Scale** (at `402px` logical width):
  - Kicker (date / circle / likes): `12.5px`, weight `700`, `opacity: 0.58`
  - Hero title (`h1`): `34px`, weight `800`, `line-height: 1.25`, `letter-spacing: -0.02em`
  - Section title (`h2`): `29px`, weight `800`, `line-height: 1.30`
  - Original quote (`body`): `14.5px`, weight `500`, `line-height: 1.78`, `opacity: 0.88`
  - Footnote (`sub`): `12px`, weight `600`, `opacity: 0.58`

## 3. Restrained Healing Palette

Keep **Jike Yellow (`#FFE411`)** as the recurring golden thread across all 9 cards. Pair with 1 calm background + 1 accent per card:

| Mood / Card Type | Background | Primary Illustration Accent | Text Color |
| :--- | :--- | :--- | :--- |
| Cover / Warm Sun | `#FAF7F0` (cream) | `#FFE411` sun + `#232220` hill | `#1E1D1B` (top) / `#F7F5F0` (bottom hill) |
| Rhythm / Rolling Hills | `#FAF4EC` (apricot cream) | `#EB6C58` coral + `#F5D5C8` blush | `#1E1D1B` |
| Home / Stillness | `#F4F2EC` (warm stone) | `#FFE411` (`22%`) sunlight + `#FFFFFF` arch | `#1E1D1B` |
| Nature / Lake / Weather | `#EEF5F0` (mist sage) | `#8CC2A4` wave + `#F08662` sunset | `#1E1D1B` |
| Travel / Escape | `#F8F9F2` (ivory lime) | `#6EB36E` & `#43884D` leaves + `#FFE411` sun | `#1E1D1B` |
| Top Liked / Late Night | `#18224D` (midnight indigo) | `#FFE411` rings/ball + `#24357A` waves | `#F7F5F0` |
| Music / Show Remedy | `#FBEAE4` (soft peach) | `#FFF3C4` stage glow + `#E66253` & `#2D2220` | `#1E1D1B` |
| Finale / New Year | `#DCECFB` (morning sky) | `#5D9BE0` sea + `#FFE411` sunrise + `#FFFFFF` boat | `#1E1D1B` (top) / `#FFFFFF` (sea) |

## 4. Organic Photo Masks (No Boxy Rectangles)

```css
.photo-circle   { border-radius: 50%; }
.photo-arch     { border-radius: 999px 999px 48px 48px; }
.photo-pebble-a { border-radius: 58% 42% 48% 52% / 54% 58% 42% 46%; }
.photo-pebble-b { border-radius: 44% 56% 52% 48% / 48% 44% 56% 52%; }
.photo-pill     { border-radius: 999px; }
```

Always apply `overflow: hidden; box-shadow: 0 12px 28px rgba(24, 22, 18, 0.12);` and `img { width: 100%; height: 100%; object-fit: cover; }`.

## 5. Tactile Riso Paper Grain

Overlay the entire canvas with a subtle SVG `feTurbulence` noise layer (`opacity: 0.09; mix-blend-mode: overlay`) so flat shapes feel like risograph-printed picture books rather than sterile vectors.

## 6. QR Code Spec

- Use `https://m.okjike.com/originalPosts/<post_id>` for individual post cards and `https://m.okjike.com/users/<username>` for cover / rhythm / finale cards (`m.okjike.com` opens cleanly in mobile browsers and deep-links into the Jike app).
- Generate with `qrcode` (`ERROR_CORRECT_M`, `border=2`, `box_size=8`), displayed at `48×48px` inside a `border-radius: 11px` white rounded pad with a subtle two-line label (`扫码看 / 原动态` or `扫码看 / 即刻主页`).

## 7. Pre-Delivery Visual QA Checklist

1. **Zero text collision**: Verify no heading, body line, or caption sits across a silhouette, hill boundary, or photo edge.
2. **Bottom-bar legibility**: If a dark hill or blue sea sits at the bottom of a light card, set `bottom_white: true` so `@Nickname` and QR hint stay crisp white.
3. **Real photo check**: Ensure multi-image posts didn't accidentally pick a QR code or text screenshot as index `0` — inspect before picking!
4. **Chromium GPU glitch prevention**: Always launch Playwright Chrome with `args=["--disable-gpu"]` on macOS to avoid occasional 3×3 tile duplication on the first captured page.
5. **Anti-cliché check**: Zero bar charts, zero glassmorphism white boxes, zero emojis in body copy, zero preachy slogans.
