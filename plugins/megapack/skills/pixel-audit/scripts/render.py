# Changed from miqdadbadjuber/anti-slop@aff9f88 (MIT): offline local HTML only, no silent resizing; distinguish simulated viewport checks.
"""Render an HTML file to a PNG at an exact canvas, and check zoom reflow / overflow.

Usage:
  python scripts/render.py page.html out.png --width 1521 --height 864 --dsf 1.25 [--ref ref.png] [--full] [--scroll-y 500] [--no-zoom-check] [--strict]

Supports URL query strings on local files (e.g. index.html?state=2). Network URLs are rejected.
With --strict, exits 1 if the viewport simulation reports any overflow or canvas-lock warning.
"""
import argparse
import pathlib
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

NO_MOTION = "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important;content-visibility:visible!important}"
PROBE = """() => {
  const d = document.documentElement, b = document.body;
  const hid = e => ["overflow", "overflowX", "overflowY"].some(k => getComputedStyle(e)[k] === "hidden");
  let offender = "";
  if (d.scrollWidth > window.innerWidth + 1) {
    let worst = 0;
    for (const el of document.querySelectorAll("*")) {
      const r = el.getBoundingClientRect();
      if (r.right > window.innerWidth + 1 && r.right > worst && el !== d && el !== b) {
        worst = r.right;
        offender = `${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""}${el.className && typeof el.className === "string" ? "." + el.className.trim().split(/\\s+/)[0] : ""} (right=${Math.round(r.right)})`;
      }
    }
  }
  return {sw: d.scrollWidth, iw: window.innerWidth, dw: d.getBoundingClientRect().width, hidden: hid(d) || hid(b), offender};
}"""


def warnings(m, label):
    out = []
    if m["sw"] > m["iw"] + 1:
        extra = f" [offender: {m['offender']}]" if m.get("offender") else ""
        out.append(f"horizontal overflow (content {m['sw']}px wide in a {m['iw']}px window){extra}. The page must fit the window.")
    if m["dw"] < m["iw"] - 2:
        out.append(f"<html> is {m['dw']:.0f}px wide in a {m['iw']}px window. Remove any fixed width on html/body.")
    if m["hidden"]:
        out.append("overflow hidden on html or body. Remove it; the page must scroll.")
    return [f"WARNING ({label}): {w}" for w in out]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("out")
    ap.add_argument("--width", type=float, required=True)
    ap.add_argument("--height", type=float, required=True)
    ap.add_argument("--dsf", type=float, default=1.0)
    ap.add_argument("--ref", help="reference PNG; match its pixel size exactly")
    ap.add_argument("--full", action="store_true", help="capture the full scroll height")
    ap.add_argument("--scroll-y", type=float, default=0.0, help="scroll to CSS px Y before screenshot (for scrolled recording keyframes)")
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--hover", help="reviewed selector for a local hover state")
    action.add_argument("--focus", help="reviewed selector for a local focus state")
    ap.add_argument("--no-zoom-check", action="store_true")
    ap.add_argument("--strict", action="store_true", help="exit 1 if viewport simulation produces any warnings")
    a = ap.parse_args()

    path_part, sep, query_part = a.html.partition("?")
    source = pathlib.Path(path_part).resolve()
    if not source.is_file() or source.suffix.lower() not in {".html", ".htm"}:
        ap.error("Render only a reviewed local HTML file")
    uri = source.as_uri() + (f"?{query_part}" if sep else "")
    out_path = pathlib.Path(a.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    found = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": round(a.width), "height": round(a.height)},
            device_scale_factor=a.dsf, offline=True, service_workers="block", accept_downloads=False,
        )
        ctx.route("**/*", lambda route: route.continue_() if route.request.url.startswith("file:") else route.abort())
        ctx.route_web_socket("**/*", lambda ws: ws.close())
        page = ctx.new_page()
        page.goto(uri, wait_until="load")
        page.add_style_tag(content=NO_MOTION)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(80)
        if a.scroll_y:
            page.evaluate("(y) => window.scrollTo(0, y)", a.scroll_y)
            page.wait_for_timeout(120)
            actual = page.evaluate("window.scrollY")
            if abs(actual - a.scroll_y) > 1:
                print(f"SCROLL MISMATCH: requested {a.scroll_y}, reached {actual}")
                browser.close()
                return 1
        if a.hover or a.focus:
            control = page.locator(a.hover or a.focus)
            if control.count() != 1:
                ap.error("State requires exactly one reviewed target")
            if a.hover:
                control.hover()
            else:
                control.focus()
            page.wait_for_timeout(120)
        found += warnings(page.evaluate(PROBE), "canvas")
        page.screenshot(path=str(out_path), full_page=a.full)
        if not a.no_zoom_check:
            page.evaluate("window.scrollTo(0, 0)")
            for zoom in (110, 90):
                page.set_viewport_size({"width": round(a.width * 100 / zoom), "height": round(a.height * 100 / zoom)})
                page.wait_for_timeout(50)
                found += warnings(page.evaluate(PROBE), f"viewport simulation {zoom}%")
        browser.close()

    for line in found:
        print(line)

    img = Image.open(out_path).convert("RGB")
    if a.ref:
        tw, th = Image.open(a.ref).size
        if img.size != (tw, th):
            print(f"SIZE MISMATCH: rendered {img.size} vs reference {(tw, th)}; fix the canvas, never pad or crop")
            return 1
    print(f"rendered {a.out}: {img.size[0]}x{img.size[1]} device px" + ("; viewport simulation: clean" if not found and not a.no_zoom_check else ""))
    if a.strict and found:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
