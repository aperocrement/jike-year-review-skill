---
name: jike-year-review
description: >
  Design and render a warm, high-aesthetic 9-card Jike (即刻) Year-in-Review ("即刻 YYYY BEST NINE")
  wallpaper set from a user's real Jike posts. Combines organic flat healing illustrations, real post
  photos in circular/arch/pebble masks, clean sans-serif typography, the official Jike logo, and
  scannable QR codes linking straight back to each original Jike post.
  Use when the user asks for: 即刻年度总结、即刻九图、Best Nine、即刻年终盘点做图、即刻年度海报.
---

# Jike Year-in-Review (即刻年度总结九图)

Turn a user's real Jike (即刻) posts from the past year into a cohesive, warm, editorial-grade 9-image set ("即刻 YYYY BEST NINE") ready to post on Jike or use as phone wallpapers — with **zero generic AI-art gloss**, **zero corporate PPT tone**, and **scannable QR codes** linking each card to the original Jike post.

## Prerequisites

- **Jike data source**: Either an exported Jike posts JSON array (oldest- or newest-first, standard Jike API post objects) OR live access via the `jike` skill (`JIKE_ACCESS_TOKEN` / `JIKE_REFRESH_TOKEN`).
- **Python 3** with `playwright`, `Pillow`, `qrcode[pil]`, `requests`, and local **Google Chrome / Chromium**.
- Bundled official Jike logo at `assets/jike_logo.png`.

---

## Workflow (4 Phases)

### Phase 1 — Mine Real Annual Data First (Never Guess)

Before asking the user creative questions, analyze their actual year of posts using `scripts/analyze_year.py`:

```bash
python3 scripts/analyze_year.py --input posts.json --year 2026
```

Extract concrete facts to ground the story:
1. **Yearly rhythm**: Total posts this year vs. previous years (often people feel they posted less, yet specific months surged).
2. **Monthly curve & late-night count**: Which months warmed up; how many posts were written between `23:00–04:59`.
3. **Photo ratio & top topics**: How many posts included photos; top Jike circles (`topic.content`).
4. **Top liked & emotionally resonant posts**: Highest-liked posts, tender daily moments, travel/weather/music/shows, small hobbies, and memorable one-liners — plus their exact `id`, `createdAt`, `likeCount`, and `pictures[].picUrl`.

---

### Phase 2 — Short Editorial Alignment (One Question at a Time)

Walk through 4 quick decisions with the user (skip any already answered):

1. **Emotional thread (Anti-"PPT / Preachy" Rule)**:
   - **FORBIDDEN**: Corporate/preachy titles like "重启之年", "成长与平衡", "双向奔赴", "破局复盘".
   - **GOOD**: Warm, human, sofa-chat framing drawn directly from their own words — e.g. *"2026，被这些小事哄开心过"*, *"今年没怎么说话，但好好生活了"*, *"相册是古早的 memory"*.
2. **Content & privacy boundaries**:
   - Confirm what to keep (travel, weather, small treasures, shows/music, friends, late-night sparks) and what to skip (workplace rants, stock losses, specific `@friend` handles, age).
3. **Canvas aspect ratio (Real-Device Tested)**:
   - **Jike Optimal (`jike_optimal`, Default & Recommended)**: `1200×2040` (`400×680 @3x`, ratio `1:1.7`). Avoids Dynamic Island pushing the bottom bar off-screen in Jike's full-screen viewer AND keeps the center `400×400` (`y: 140–540px`) 1:1 crop completely clean for Jike's 9-grid feed thumbnail.
   - **Portrait (`portrait34`)**: `1080×1440` (`360×480 @3x`) for Xiaohongshu.
   - **Square (`square11`)**: `1080×1080` (`360×360 @3x`) for zero-crop grid.
4. **9-card storyboard sign-off**:
   - Present a concise 9-row table (Page, Theme Color, Flat Illustration Motif + Human Silhouette, Selected Original Photo & Exact Quote, Target QR URL) and get a quick "go" before rendering.

---

### Phase 3 — Visual Design Rules (Hard-Won Aesthetic Guardrails)

Read [references/design_system.md](references/design_system.md) for the exact palette, organic mask CSS, and SVG illustration recipes. Follow every rule strictly:

1. **Pure Sans-Serif Bold Typography**: Use clean geometric/humanist Chinese sans-serif (`PingFang SC`, `Hiragino Sans GB`, `Noto Sans SC` Heavy/Semibold). **Never use serif/Songti fonts.**
2. **Organic & Rounded Contours Only**: Mask all original photos with **circles, arches, smooth irregular pebbles, or pills**. Avoid boxy rectangular photo frames, sharp triangles, or rigid grids.
3. **Flat Healing Illustration Shapes + Subtle Riso Grain**:
   - Use large, calm flat color-block illustrations (sun, rolling rounded hills, window sunlight, wavy lake, tropical leaves, headphones rings, warm stage light, boat) overlaid with subtle matte paper grain (`opacity: 0.08–0.10`).
   - **Never** use glossy/realistic AI paintings, glassmorphism white cards, stat-box Bento grids, bar charts, or scattered emojis.
   - Express annual rhythm with **soft rolling hills** (marking the peak month with a tiny sun/figure) — **never a bar chart**.
4. **Add Human Warmth**: Place understated, warm flat human (or human + pet) silhouettes in the illustrations (sitting by the sun, arms open on the peak hill, two friends by the lake, wearing headphones, waving from a boat). When the user has a meaningful photo with people (e.g. a show/concert/dance), trace its actual pose into a joyful flat silhouette!
5. **Restrained Color Economy**: Anchor the set with **Jike Yellow (`#FFE411`)**, **warm cream (`#FAF7F0`)**, and **charcoal (`#1E1D1B`)**; add at most **1 low-saturation healing accent color per card** (sage mint, soft coral, glacier sky, midnight indigo, peach pink).
6. **1:1 Feed Thumbnail Safe Zone (Critical for Jike 9-Grid)**:
   - Jike crops every card to a **centered `1:1` square** in the feed timeline. On a `400×680` canvas, that crop is **`y = 140px` to `y = 540px`**.
   - **NEVER let text cross `y = 140px` or `y = 540px`** (otherwise half-sliced letters poke into the 9-grid thumbnail and ruin the gentle feel). Keep titles cleanly above `y = 134px`, place the hero illustration + organic photos cleanly inside `140–540px`, and keep quotes + bottom bar cleanly below `y = 546px`.
7. **Anti-AI Copywriting Rule (Speak Like a Real Human Friend)**:
   - **FORBIDDEN**: Balanced poetic clichés or fake literary prose (e.g. "上半年轻声低语，八月突然热起来", "在折腾与松弛之间", "安静的呼吸感", "精神良药", "年度节奏").
   - **REQUIRED**: Write like a warm friend chatting over coffee — short, plain, specific, slightly conversational, and let the user's own real quotes carry the emotion.
8. **Unified Branding + Scannable Jike QR Codes**:
   - **Top bar (all 9 cards)**: Official Jike logo (`assets/jike_logo.png`) + `即刻 YYYY BEST NINE` on the left; `01 / 09` .. `09 / 09` on the right.
   - **Bottom bar (all 9 cards)**: User's circular avatar + `@Nickname` + date/subtitle on the left; a real scannable `44×44px` rounded QR code on the right (`扫码看原动态` → `https://m.okjike.com/originalPosts/<post_id>`, or `扫码看即刻主页` → `https://m.okjike.com/users/<username>`).

---

### Phase 4 — Render, Visually Inspect, and Deliver

1. Download the user's avatar and selected original post photos into a local assets folder.
2. Build a `spec.json` (or customize `scripts/render_best_nine.py`) and run the renderer with headless Chrome **`--disable-gpu`** (prevents Chromium macOS GPU tile-glitch artifacts on first page screenshot):

```bash
python3 scripts/render_best_nine.py --spec spec.json --out-dir ./output
```

3. **Mandatory Dual Visual QA**: Always inspect BOTH generated previews before delivering:
   - `best_nine_grid.png` (full-screen vertical cards)
   - `jike_feed_preview_3x3.png` (simulated Jike 1:1 center-cropped 9-grid!)
   Check for:
   - Zero sliced/half-visible text at the top or bottom edge of any 1:1 feed tile;
   - Zero text overlapping silhouettes, hills, or photo masks;
   - Crisp bottom-bar legibility (flip `bottom_white: true` over dark hills/seas);
   - Natural, human, non-AI-sounding copy on every card.
4. Fix any visual flaw immediately, re-render, verify again, and deliver all 9 full-res PNGs plus the `3×3` overview grid.

---

## Bundled Resources

- **[assets/jike_logo.png](assets/jike_logo.png)** — Official Jike yellow-and-blue rounded-square logo.
- **[scripts/analyze_year.py](scripts/analyze_year.py)** — Extracts yearly comparison, monthly rhythm, late-night count, top topics, top-liked posts, and photo URLs from a Jike posts JSON file.
- **[scripts/render_best_nine.py](scripts/render_best_nine.py)** — Config-driven Playwright + Pillow + QRCode renderer that outputs 9 crisp high-DPI wallpapers (`1206×2622` by default) and a `3×3` visual QA grid.
- **[references/design_system.md](references/design_system.md)** — Color tokens, organic photo masks, flat illustration & human silhouette patterns, and QA checklist.
