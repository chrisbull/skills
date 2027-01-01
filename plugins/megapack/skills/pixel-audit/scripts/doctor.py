# Changed from miqdadbadjuber/anti-slop@aff9f88 (MIT): check OCR prerequisites, not installation commands.
"""Report local pixel-audit prerequisites without installing anything."""
import importlib.util
import pathlib
import shutil
import sys


def module(name):
    try:
        return importlib.util.find_spec(name) is not None
    except ImportError:
        return False


def chromium():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            ep = p.chromium.executable_path
            return bool(ep) and pathlib.Path(ep).is_file()
    except Exception:
        return False


def main():
    checks = {
        "Pillow": module("PIL"), "NumPy": module("numpy"), "SciPy": module("scipy"),
        "Playwright": module("playwright"), "Playwright Chromium": chromium(),
        "ffmpeg": bool(shutil.which("ffmpeg")), "ffprobe": bool(shutil.which("ffprobe")),
        "OCR (required for strict matches)": bool(module("pytesseract") and shutil.which("tesseract")) or (
            sys.platform == "win32" and all(module("winrt.windows." + name) for name in
                                           ("media.ocr", "graphics.imaging", "storage.streams"))),
    }
    for name, ok in checks.items():
        print(("ok   " if ok else "MISS ") + name)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
