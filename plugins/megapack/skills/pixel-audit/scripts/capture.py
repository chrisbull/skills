# Changed from miqdadbadjuber/anti-slop@aff9f88 (MIT): fresh, read-only same-origin browser; authorized local states and opt-in HTTPS measurements only.
"""Capture a live page for link mode or design.md extraction.

Usage:
  python scripts/capture.py <url> <workdir> [--width 1520] [--height 848] [--dsf 1.25]
                            [--viewport] [--approved-site] [--states states.json]

Writes into <workdir> (recommended: .pixel-work):
  before.png       full-page screenshot (or the viewport with --viewport)
  dom.html         DOM with data-px id on every element
  dump.json        page size, viewport, computed styles, fonts, and design tokens
  stylesheets.json local CSS cache captured by the browser for offline freeze.py

states.json (optional): [{"name": "state2", "selector": "...", "action": "click"}]
Supported actions: click, hover, focus. Each state writes <name>.png, <name>.html, and <name>.json.

If the page answers with a CAPTCHA, slider, or bot wall, the script exits 2 and
stops. Never solves or bypasses challenges.
"""
import argparse
import ipaddress
import socket
import json
import pathlib
import re
import sys
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ALLOWED_ACTIONS = {"click", "hover", "focus"}
STATE_NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")

STYLE_PROPS = [
    "display", "position", "top", "right", "bottom", "left",
    "width", "height", "minWidth", "maxWidth", "minHeight", "maxHeight",
    "marginTop", "marginRight", "marginBottom", "marginLeft",
    "paddingTop", "paddingRight", "paddingBottom", "paddingLeft",
    "borderTopWidth", "borderRightWidth", "borderBottomWidth", "borderLeftWidth",
    "borderTopColor", "borderRightColor", "borderBottomColor", "borderLeftColor",
    "borderTopStyle", "borderRightStyle", "borderBottomStyle", "borderLeftStyle",
    "borderRadius", "boxSizing",
    "backgroundColor", "backgroundImage", "backgroundSize", "backgroundPosition",
    "color", "fontFamily", "fontSize", "fontWeight", "fontStyle", "lineHeight",
    "letterSpacing", "fontVariationSettings", "fontFeatureSettings",
    "textAlign", "textTransform", "textDecoration", "whiteSpace",
    "boxShadow", "opacity", "visibility", "transform", "translate", "rotate", "scale",
    "overflow", "overflowX", "overflowY", "zIndex",
    "flexDirection", "flexWrap", "justifyContent", "alignItems", "gap",
    "gridTemplateColumns", "gridTemplateRows",
]

COLLECT = """([props, fullPage]) => {
  const xOffset = fullPage ? window.scrollX : 0;
  const yOffset = fullPage ? window.scrollY : 0;
  const els = [...document.querySelectorAll('*')];
  const copy = document.documentElement.cloneNode(true);
  [copy, ...copy.querySelectorAll('*')].forEach((el,i) => el.setAttribute('data-px', String(i)));
  // Read open shadow roots in place. Never project their scoped styles onto the host page.
  for (const el of els) {
    if (el.shadowRoot) els.push(...el.shadowRoot.querySelectorAll('*'));
  }
  const records = els.map((el, i) => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    const style = {};
    for (const p of props) style[p] = cs[p];
    const bg = cs.backgroundImage && cs.backgroundImage.includes('url(');
    const isMedia = el.tagName === 'IMG' || el.tagName === 'VIDEO' || bg;
    const cls = (el.getAttribute('class') || '').toLowerCase();
    const aria = (el.getAttribute('aria-label') || '').toLowerCase();
    const alt = (el.getAttribute('alt') || '').toLowerCase();
    const idAttr = (el.getAttribute('id') || '').toLowerCase();
    const inChrome = !!el.closest('header, nav, footer');
    const inHomeLink = !!(el.closest('a[href="/"], a[href="./"]'));
    const hasLogoWord = cls.includes('logo') || cls.includes('brand') || aria.includes('logo') || alt.includes('logo') || idAttr.includes('logo');
    const isLogoSvg = el.tagName === 'svg' && r.width > 0 && r.height > 0 && (
      hasLogoWord || (inChrome && inHomeLink && (r.width >= 56 || r.height >= 24))
    );
    const isLogoImg = el.tagName === 'IMG' && (hasLogoWord || (inChrome && inHomeLink));
    const box = {x: Math.round(r.left + xOffset), y: Math.round(r.top + yOffset), w: Math.round(r.width), h: Math.round(r.height)};
    const attrs = {
      href: el.getAttribute('href') || undefined,
      src: el.getAttribute('src') || undefined,
      alt: el.getAttribute('alt') || undefined,
      class: el.getAttribute('class') || undefined,
      role: el.getAttribute('role') || undefined,
      type: el.getAttribute('type') || undefined,
      placeholder: el.getAttribute('placeholder') || undefined,
    };
    return {
      id: i,
      shadow: el.getRootNode() !== document,
      visible: el.checkVisibility({opacityProperty:true, visibilityProperty:true}),
      tag: el.tagName.toLowerCase(),
      text: el.children.length === 0 ? (el.textContent || '').trim().slice(0, 200) : '',
      box,
      isImage: isMedia || isLogoSvg,
      isVideo: el.tagName === 'VIDEO',
      isLogo: isLogoSvg || isLogoImg,
      isIcon: el.tagName === 'svg' && !(isLogoSvg),
      attrs,
      style,
    };
  });
  return [records, '<!doctype html>' + copy.outerHTML];
}"""

META_COLLECT = """() => {
  const fonts = [];
  if (document.fonts) {
    for (const f of document.fonts) {
      if (f.status === 'loaded') fonts.push({family: f.family, weight: f.weight, style: f.style});
    }
  }
  const sheets = [...document.querySelectorAll('link[rel~="stylesheet"]')].map(l => l.href).filter(Boolean);
  return {title: document.title, fonts, sheets};
}"""

NO_MOTION = "*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important;content-visibility:visible!important}"

BLOCKED = [
    "captcha", "verify to ensure normal access", "drag the slider",
    "are you a human", "unusual traffic", "checking your browser",
]


def detect_machine_dsf(default=1.25):
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop\WindowMetrics") as k:
                dpi, _ = winreg.QueryValueEx(k, "AppliedDPI")
                return round(float(dpi) / 96.0, 3)
        except Exception:
            pass
    return default


def check_page(page, url, parser):
    if page.url.split("#", 1)[0] != url.split("#", 1)[0]:
        parser.error("Unexpected navigation; stop and review the reference")
    text = page.locator("body").inner_text().lower()
    if any(marker in text for marker in BLOCKED) or page.locator('input[type="password"]').count():
        parser.error("BLOCKED: sign-in or bot protection. Stop; use a supplied reference instead.")


def public_destination(host):
    # Reject private, link-local, special-use and mixed answers before sending any HTTP request.
    try:
        addresses = {ipaddress.ip_address(result[4][0]) for result in socket.getaddrinfo(host, 443)}
    except (ValueError, OSError, UnicodeError):
        return False
    return bool(addresses) and all(addr.is_global and not addr.is_multicast for addr in addresses)


def save(outdir, name, data):
    (outdir / name).write_text(json.dumps(data, indent=1), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("outdir")
    ap.add_argument("--width", type=int, default=1520)
    ap.add_argument("--height", type=int, default=848)
    ap.add_argument("--dsf", type=float, default=None)
    ap.add_argument("--viewport", action="store_true", help="capture the viewport instead of the full page")
    ap.add_argument("--approved-site", action="store_true", help="allow a reviewed public HTTPS reference for measurement only")
    ap.add_argument("--states", help="states.json with selector/action pairs")
    a = ap.parse_args()

    origin = urlsplit(a.url)
    local = origin.hostname in {"localhost", "127.0.0.1", "::1"}
    if (origin.query or origin.fragment or any(c.isspace() for c in a.url)
            or not origin.hostname or origin.username is not None or origin.password is not None
            or origin.scheme not in {"http", "https"} or "\\" in a.url
            or (not local and (not a.approved_site or origin.scheme != "https" or a.states
                              or origin.port not in (None, 443) or not public_destination(origin.hostname)))):
        ap.error("Use a local HTTP(S) preview or an approved public HTTPS site without credentials or actions")

    # Compare browser-canonical origins, including the trailing slash on a bare host.
    url = origin._replace(path=origin.path or "/").geturl()

    def read_only(route):
        request = route.request
        url = urlsplit(request.url)
        if (request.method != "GET" or (url.scheme, url.netloc) != (origin.scheme, origin.netloc)
                or (not local and url.query)):
            return route.abort()
        # Do not follow a redirect into a different origin or a login flow.
        response = route.fetch(max_redirects=0)
        if 300 <= response.status < 400:
            return route.abort()
        route.fulfill(response=response)

    dsf = a.dsf if a.dsf is not None else detect_machine_dsf()
    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": a.width, "height": a.height}, device_scale_factor=dsf,
                                service_workers="block", accept_downloads=False)
        context.route("**/*", read_only)
        context.route_web_socket("**/*", lambda ws: ws.close())
        page = context.new_page()
        captured_css = {}

        def on_response(resp):
            try:
                if resp.status == 200 and (
                    resp.request.resource_type == "stylesheet"
                    or "text/css" in (resp.headers.get("content-type") or "").lower()
                ):
                    body = resp.text()
                    if len(body) <= 5_000_000:
                        captured_css[resp.url] = body
                        if resp.request.url != resp.url:
                            captured_css[resp.request.url] = body
            except Exception:
                pass

        page.on("response", on_response)
        response = page.goto(a.url, wait_until="domcontentloaded", timeout=60000)
        if not response or not response.ok:
            ap.error("Capture blocked: unsuccessful response")
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
        page.evaluate("() => document.fonts && document.fonts.ready")

        page.add_style_tag(content=NO_MOTION)
        height = page.evaluate("() => document.documentElement.scrollHeight")
        for y in range(0, min(height, 30000), 600):
            page.evaluate("(y) => window.scrollTo(0, y)", y)
            page.wait_for_timeout(60)
        page.evaluate("() => window.scrollTo(0, 0)")
        page.evaluate("() => Promise.race([Promise.all([...document.images].filter(i => !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r }))), new Promise(r => setTimeout(r, 5000))])")
        page.wait_for_timeout(300)

        check_page(page, url, ap)

        page.evaluate("() => window.scrollTo(0, 0)")
        page.mouse.move(1, 1)
        page.wait_for_timeout(400)

        shot = outdir / "before.png"
        page.screenshot(path=str(shot), full_page=not a.viewport)
        size = page.evaluate("() => ({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight, vw: innerWidth, vh: innerHeight})")
        meta = page.evaluate(META_COLLECT)
        records, html = page.evaluate(COLLECT, [STYLE_PROPS, not a.viewport])

        dom_sheets = page.evaluate("""() => {
          const out = {};
          for (const s of document.styleSheets) {
            if (!s.href) continue;
            try {
              out[s.href] = [...s.cssRules].map(r => r.cssText).join('\\n');
            } catch {}
          }
          return out;
        }""")
        for href, txt in dom_sheets.items():
            if href not in captured_css and txt:
                captured_css[href] = txt

        if local:
            (outdir / "dom.html").write_text(html, encoding="utf-8")
            save(outdir, "stylesheets.json", captured_css)
        save(outdir, "dump.json", {
            "url": a.url,
            "viewport": {"width": a.width, "height": a.height, "dsf": dsf},
            "page": size,
            "meta": meta,
            "fullPage": not a.viewport,
            "screenshot": shot.name,
            "elements": records,
        })
        print(f"captured {len(records)} elements | {len(captured_css)} stylesheets | page {size['w']}x{size['h']} CSS px | dsf {dsf} | screenshot {shot.name}")

        if a.states:
            states = json.loads(pathlib.Path(a.states).read_text(encoding="utf-8-sig"))
            if not isinstance(states, list) or len(states) > 4:
                ap.error("Use up to four reviewed local UI states")
            seen = {"dump", "before", "dom", "stylesheets", "masks", "targets", "states"}
            for st in states:
                name = str(st.get("name") or "state").strip()
                if not STATE_NAME_RE.fullmatch(name) or name.casefold() in seen:
                    raise ValueError(f"Invalid state name {name!r}; only letters, digits, '_' and '-' are allowed.")
                seen.add(name.casefold())
                selector, action = st["selector"], st.get("action")
                if action not in ALLOWED_ACTIONS:
                    raise ValueError(f"Unsupported action {action!r}; allowed: click, hover, focus")
                loc = page.locator(selector)
                if loc.count() != 1:
                    ap.error("Each state selector must identify exactly one control")
                if action == "hover":
                    loc.hover()
                elif action == "focus":
                    loc.focus()
                else:
                    loc.click()
                page.wait_for_timeout(400)
                check_page(page, url, ap)
                page.screenshot(path=str(outdir / f"{name}.png"), full_page=not a.viewport)
                st_records, state_html = page.evaluate(COLLECT, [STYLE_PROPS, not a.viewport])
                (outdir / f"{name}.html").write_text(state_html, encoding="utf-8")
                save(outdir, f"{name}.json", {
                    "state": name,
                    "action": action,
                    "selector": selector,
                    "screenshot": f"{name}.png",
                    "elements": st_records,
                })
                print(f"state {name}: {action} on {selector} ({len(st_records)} elements)")

        browser.close()


if __name__ == "__main__":
    main()
