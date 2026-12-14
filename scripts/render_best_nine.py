#!/usr/bin/env python3
"""Render a 9-card Jike Year-in-Review ("即刻 YYYY BEST NINE") set from a JSON spec.

Features:
- Organic flat-grain healing aesthetic (sans-serif bold typography, subtle Riso grain)
- Official Jike logo in top bar + user avatar & handle in bottom bar
- Real scannable Jike QR code in bottom-right of every card
- Software rendering (--disable-gpu) to avoid macOS Chromium GPU tile glitches
- Automatic 3x3 visual QA grid export (best_nine_grid.png)

Usage:
  python3 scripts/render_best_nine.py --spec spec.json --out-dir ./output [--preset iphone17pro]
"""

import argparse
import base64
import json
import os
from io import BytesIO
from pathlib import Path
from typing import Optional

import qrcode
from PIL import Image
from playwright.sync_api import sync_playwright

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOGO = SKILL_ROOT / "assets" / "jike_logo.png"

PRESETS = {
    "jike_optimal": (400, 680, 3),  # 1200 x 2040 (ratio 1:1.7 — zero Dynamic Island cutoff + clean 1:1 feed crop)
    "iphone17pro": (402, 874, 3),   # 1206 x 2622
    "vertical916": (360, 640, 3),   # 1080 x 1920
    "portrait34": (360, 480, 3),    # 1080 x 1440
    "square11": (360, 360, 3),      # 1080 x 1080
}


def b64_img(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def make_qr_b64(url: str, fg: str = "#1C1C1E", bg: str = "#FFFFFF") -> str:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fg, back_color=bg)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def find_chrome() -> Optional[str]:
    candidates = [
        os.environ.get("CHROME_EXECUTABLE_PATH"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None


def build_base_css(width: int, height: int) -> str:
    return f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {width}px;
  height: {height}px;
  overflow: hidden;
  -webkit-font-smoothing: antialiased;
  font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Helvetica Neue", sans-serif;
}}
.canvas {{
  position: relative;
  width: {width}px;
  height: {height}px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.grain {{
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 40;
  opacity: 0.09;
  mix-blend-mode: overlay;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.88' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}}
.topbar {{
  position: relative;
  z-index: 50;
  padding: 58px 26px 0 26px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.brand {{ display: flex; align-items: center; gap: 8px; }}
.brand img {{ width: 22px; height: 22px; border-radius: 6px; display: block; }}
.brand-text {{ font-size: 11.5px; font-weight: 700; letter-spacing: 0.06em; }}
.page-num {{ font-size: 11.5px; font-weight: 700; letter-spacing: 0.08em; opacity: 0.48; font-variant-numeric: tabular-nums; }}
.bottombar {{
  position: relative;
  z-index: 50;
  padding: 0 26px 36px 26px;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
}}
.user-col {{ display: flex; flex-direction: column; gap: 5px; }}
.user-chip {{ display: flex; align-items: center; gap: 8px; }}
.user-chip img {{ width: 24px; height: 24px; border-radius: 50%; object-fit: cover; }}
.user-name {{ font-size: 13px; font-weight: 700; }}
.foot-meta {{ font-size: 10.5px; font-weight: 600; opacity: 0.55; letter-spacing: 0.03em; }}
.qr-wrap {{ display: flex; align-items: flex-end; gap: 8px; }}
.qr-hint {{ text-align: right; font-size: 9.5px; font-weight: 600; line-height: 1.45; opacity: 0.58; }}
.qr-box {{
  width: 48px; height: 48px; border-radius: 11px; overflow: hidden;
  background: #FFFFFF; padding: 3px; box-shadow: 0 4px 14px rgba(0,0,0,0.08); flex-shrink: 0;
}}
.qr-box img {{ width: 100%; height: 100%; display: block; }}
.light {{ color: #1E1D1B; }}
.dark {{ color: #F7F5F0; }}
.kicker {{ font-size: 12.5px; font-weight: 700; letter-spacing: 0.04em; opacity: 0.58; margin-bottom: 8px; }}
.h1 {{ font-size: 34px; font-weight: 800; line-height: 1.25; letter-spacing: -0.02em; }}
.h2 {{ font-size: 29px; font-weight: 800; line-height: 1.3; letter-spacing: -0.02em; }}
.body {{ font-size: 14.5px; font-weight: 500; line-height: 1.78; opacity: 0.88; }}
.sub {{ font-size: 12px; font-weight: 600; line-height: 1.6; opacity: 0.58; }}
.photo-circle {{ border-radius: 50%; overflow: hidden; box-shadow: 0 12px 28px rgba(24, 22, 18, 0.12); }}
.photo-arch {{ border-radius: 999px 999px 48px 48px; overflow: hidden; box-shadow: 0 12px 28px rgba(24, 22, 18, 0.12); }}
.photo-pebble-a {{ border-radius: 58% 42% 48% 52% / 54% 58% 42% 46%; overflow: hidden; box-shadow: 0 12px 28px rgba(24, 22, 18, 0.12); }}
.photo-pebble-b {{ border-radius: 44% 56% 52% 48% / 48% 44% 56% 52%; overflow: hidden; box-shadow: 0 12px 28px rgba(24, 22, 18, 0.12); }}
.photo-pill {{ border-radius: 999px; overflow: hidden; box-shadow: 0 14px 32px rgba(0, 0, 0, 0.28); }}
.photo-circle img, .photo-arch img, .photo-pebble-a img, .photo-pebble-b img, .photo-pill img {{
  width: 100%; height: 100%; object-fit: cover; display: block;
}}
"""


def render_card_html(spec: dict, card: dict, idx: int, total: int, logo_b64: str, avatar_b64: str, base_css: str) -> str:
    mode = card.get("mode", "light")
    bg = card.get("background", "#FAF7F0")
    brand_title = spec.get("brand_title", f"即刻 {spec.get('year', 2026)} BEST NINE")
    handle = spec.get("handle", "@Jiker")
    foot_meta = card.get("foot_meta", "")
    qr_url = card.get("qr_url") or spec.get("profile_url", "https://web.okjike.com")
    qr_label = card.get("qr_label", "扫码看<br>原动态")
    bottom_white = bool(card.get("bottom_white", False))
    b_style = ' style="color:#FFFFFF;"' if bottom_white else ""
    qr_src = make_qr_b64(qr_url)

    # Support direct inner_html for custom SVG compositions, or structured fields
    if "inner_html" in card:
        inner = card["inner_html"]
    else:
        svg_art = card.get("svg_art", "")
        kicker = card.get("kicker", "")
        title = card.get("title", "")
        title_cls = card.get("title_class", "h1")
        body = card.get("body", "")
        sub = card.get("sub", "")
        middle_html = card.get("middle_html", "")
        inner = f"""
{svg_art}
<div style="position:relative;z-index:20;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding:34px 26px 26px 26px;">
  <div>
    <div class="kicker">{kicker}</div>
    <div class="{title_cls}">{title}</div>
  </div>
  {middle_html}
  <div>
    <div class="body">{body}</div>
    {f'<div class="sub" style="margin-top:8px;">{sub}</div>' if sub else ''}
  </div>
</div>
"""

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>{base_css}</style>
</head>
<body>
  <div class="canvas {mode}" style="background:{bg};">
    <div class="grain"></div>
    <div class="topbar">
      <div class="brand">
        <img src="{logo_b64}" alt="即刻">
        <span class="brand-text">{brand_title}</span>
      </div>
      <div class="page-num">{idx:02d} / {total:02d}</div>
    </div>
    {inner}
    <div class="bottombar"{b_style}>
      <div class="user-col">
        <div class="user-chip">
          <img src="{avatar_b64}" alt="{handle}">
          <span class="user-name">{handle}</span>
        </div>
        <div class="foot-meta"{' style="opacity:0.72;"' if bottom_white else ""}>{foot_meta}</div>
      </div>
      <div class="qr-wrap">
        <div class="qr-hint"{' style="opacity:0.78;"' if bottom_white else ""}>{qr_label}</div>
        <div class="qr-box"><img src="{qr_src}" alt="QR"></div>
      </div>
    </div>
  </div>
</body>
</html>"""


def main():
    parser = argparse.ArgumentParser(description="Render 9 Jike Year-in-Review wallpapers from spec.json")
    parser.add_argument("--spec", required=True, help="Path to JSON spec file")
    parser.add_argument("--out-dir", required=True, help="Directory for output PNGs")
    parser.add_argument("--preset", default="jike_optimal", choices=list(PRESETS.keys()))
    args = parser.parse_args()

    spec_path = Path(args.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    width, height, scale = PRESETS[args.preset]
    base_css = build_base_css(width, height)

    logo_path = Path(spec["logo_path"]) if spec.get("logo_path") else DEFAULT_LOGO
    logo_b64 = b64_img(logo_path)
    avatar_b64 = b64_img(Path(spec["avatar_path"]))

    cards = spec.get("cards") or []
    if not cards:
        raise SystemExit("spec.json must contain a non-empty 'cards' array")

    rendered = []
    chrome_path = find_chrome()
    launch_kwargs = {"args": ["--disable-gpu"]}
    if chrome_path:
        launch_kwargs["executable_path"] = chrome_path

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=scale)
        page = ctx.new_page()
        for idx, card in enumerate(cards, 1):
            html_str = render_card_html(spec, card, idx, len(cards), logo_b64, avatar_b64, base_css)
            page.set_content(html_str, wait_until="load")
            page.wait_for_timeout(120)
            fname = card.get("filename") or f"{idx:02d}_card.png"
            out_path = out_dir / fname
            page.screenshot(path=str(out_path), full_page=False)
            rendered.append(out_path)
            print(f"Rendered {out_path.name} ({width * scale}x{height * scale})")
        browser.close()

    # Build 3x3 overview grid when 9 cards exist
    cols = 3
    rows = (len(rendered) + cols - 1) // cols
    gap, pad = 24, 36
    grid = Image.new("RGB", (pad * 2 + width * cols + gap * (cols - 1), pad * 2 + height * rows + gap * (rows - 1)), (238, 236, 230))
    for i, img_path in enumerate(rendered):
        r, c = divmod(i, cols)
        with Image.open(img_path) as im:
            grid.paste(im.convert("RGB").resize((width, height), Image.Resampling.LANCZOS), (pad + c * (width + gap), pad + r * (height + gap)))
    grid_path = out_dir / "best_nine_grid.png"
    grid.save(grid_path, quality=92)
    print(f"Saved overview grid: {grid_path}")

    # Also build simulated Jike 1:1 center-cropped 9-grid feed preview
    tile = 320
    fgap, fpad = 10, 24
    fgrid = Image.new("RGB", (fpad * 2 + tile * cols + fgap * (cols - 1), fpad * 2 + tile * rows + fgap * (rows - 1)), (255, 255, 255))
    for i, img_path in enumerate(rendered):
        r, c = divmod(i, cols)
        with Image.open(img_path) as im:
            im = im.convert("RGB")
            w_im, h_im = im.size
            side = min(w_im, h_im)
            left = (w_im - side) // 2
            top = (h_im - side) // 2
            cropped = im.crop((left, top, left + side, top + side)).resize((tile, tile), Image.Resampling.LANCZOS)
            fgrid.paste(cropped, (fpad + c * (tile + fgap), fpad + r * (tile + fgap)))
    fgrid_path = out_dir / "jike_feed_preview_3x3.png"
    fgrid.save(fgrid_path, quality=92)
    print(f"Saved Jike 1:1 feed preview: {fgrid_path}")


if __name__ == "__main__":
    main()
