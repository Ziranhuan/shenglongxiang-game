from __future__ import annotations

import os
from pathlib import Path

import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BASE_DIR = Path(__file__).resolve().parent
HTML_PATH = BASE_DIR / "poster_a3.html"
PDF_PATH = BASE_DIR / "嵊笼乡_剡城寻味_A3展示海报_印刷版.pdf"
PNG_300DPI_PATH = BASE_DIR / "嵊笼乡_剡城寻味_A3展示海报_300DPI.png"

SCRATCH_DIR = Path(
    r"C:\Users\Wei\.gemini\antigravity\brain\9caafcf7-237f-4507-9f3b-ba3b57080df7\scratch"
)
PREVIEW_PATH = SCRATCH_DIR / "poster_preview.png"
CROP_HERO_PATH = SCRATCH_DIR / "crop_hero.png"
CROP_MID_PATH = SCRATCH_DIR / "crop_mid.png"
CROP_FOOTER_PATH = SCRATCH_DIR / "crop_footer.png"

TARGET_A3_PX = (3508, 4961)  # ISO A3 297x420 mm at 300 DPI


def render() -> None:
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    raw_shot = SCRATCH_DIR / "poster_raw_4x.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE_PATH, headless=True)
        context = browser.new_context(
            viewport={"width": 1123, "height": 1587},
            device_scale_factor=4,
        )
        page = context.new_page()
        page.goto(HTML_PATH.as_uri(), wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(400)

        checks = page.evaluate(
            """() => {
                const poster = document.getElementById('poster');
                const imgs = Array.from(document.querySelectorAll('img')).map(img => ({
                    alt: img.alt,
                    src: img.getAttribute('src'),
                    complete: img.complete,
                    naturalWidth: img.naturalWidth,
                    naturalHeight: img.naturalHeight,
                    display: getComputedStyle(img).display
                }));
                const loadedFonts = Array.from(document.fonts)
                    .filter(f => f.status === 'loaded')
                    .map(f => f.family);
                const blocks = ['.hero', '.band-2', '.band-3', '.footer'].map(sel => {
                    const el = document.querySelector(sel);
                    const r = el.getBoundingClientRect();
                    return { sel, top: r.top, bottom: r.bottom, height: r.height, scrollH: el.scrollHeight, clientH: el.clientHeight };
                });
                return {
                    posterWidth: poster.clientWidth,
                    posterHeight: poster.clientHeight,
                    scrollWidth: poster.scrollWidth,
                    scrollHeight: poster.scrollHeight,
                    loadedFonts: [...new Set(loadedFonts)],
                    imgs,
                    blocks
                };
            }"""
        )

        print("Poster box:", checks["posterWidth"], "x", checks["posterHeight"],
              "scroll:", checks["scrollWidth"], "x", checks["scrollHeight"])
        print("Loaded fonts:", checks["loadedFonts"])
        for img in checks["imgs"]:
            print(f"IMG [{img['alt']}]: natural={img['naturalWidth']}x{img['naturalHeight']} display={img['display']}")
            if img["src"] != "./qr.png" and img["naturalWidth"] == 0:
                raise RuntimeError(f"Asset failed to load: {img}")
        for blk in checks["blocks"]:
            print(f"BLOCK {blk['sel']}: top={blk['top']:.1f} bottom={blk['bottom']:.1f} h={blk['height']:.1f} scrollH={blk['scrollH']}")

        if checks["scrollHeight"] > checks["posterHeight"] + 2 or checks["scrollWidth"] > checks["posterWidth"] + 2:
            raise RuntimeError("Poster content overflows A3 canvas!")

        # Export exact A3 print PDF
        page.pdf(
            path=str(PDF_PATH),
            width="297mm",
            height="420mm",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )

        # Capture high-res PNG of .poster
        page.locator("#poster").screenshot(path=str(raw_shot))
        browser.close()

    # Normalize Chromium's rounded media box to exact ISO A3 dimensions.
    with fitz.open(PDF_PATH) as print_doc:
        if len(print_doc) != 1:
            raise RuntimeError("A3 poster must contain exactly one page!")
        print_doc[0].set_mediabox(fitz.Rect(0, 0, 297 * 72 / 25.4, 420 * 72 / 25.4))
        print_pdf_bytes = print_doc.tobytes(garbage=4, deflate=True)
    PDF_PATH.write_bytes(print_pdf_bytes)

    # Resample to exact 300 DPI A3 (3508 x 4961)
    with Image.open(raw_shot) as im:
        print("Raw capture size:", im.size)
        im_rgb = im.convert("RGB")
        im_300 = im_rgb.resize(TARGET_A3_PX, Image.Resampling.LANCZOS)
        im_300.save(PNG_300DPI_PATH, format="PNG", dpi=(300, 300), optimize=True)

        # Save preview + inspection crops in scratch dir
        preview = im_300.resize((1169, 1654), Image.Resampling.LANCZOS)
        preview.save(PREVIEW_PATH, format="PNG")

        w, h = im_300.size
        im_300.crop((0, 0, w, int(h * 0.37))).save(CROP_HERO_PATH, format="PNG")
        im_300.crop((0, int(h * 0.34), w, int(h * 0.87))).save(CROP_MID_PATH, format="PNG")
        im_300.crop((0, int(h * 0.84), w, h)).save(CROP_FOOTER_PATH, format="PNG")

    # Validate outputs
    with Image.open(PNG_300DPI_PATH) as check_im:
        print("Saved 300DPI PNG:", check_im.size, "dpi=", check_im.info.get("dpi"))
    doc = fitz.open(PDF_PATH)
    rect = doc[0].rect
    print(f"Saved PDF: pages={len(doc)}, rect={rect.width:.2f}x{rect.height:.2f} pt ({rect.width*25.4/72:.2f}x{rect.height*25.4/72:.2f} mm)")
    doc.close()


if __name__ == "__main__":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    render()
