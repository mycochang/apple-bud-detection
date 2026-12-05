"""
Plain, page-friendly qualitative comparison composite.

Design choices (per user feedback):
  - WHOLE uncropped images (no center crop)
  - NO colored title bars  (clean monochrome layout)
  - NO mAP scores attached to titles  (just model names)
  - Bigger, well-spaced text that does not wrap or cross panel edges
  - Aspect designed for thesis A4 page at ~25% page-width per model panel
    (original on top spans full width)

Layout:
  ┌──────────────────────────────────────────────────────────────┐
  │           입력 영상 (Original)                                  │
  │           full-width                                          │
  ├──────────────────────────────┬───────────────────────────────┤
  │   YOLOv8s                    │   YOLO11s                     │
  ├──────────────────────────────┼───────────────────────────────┤
  │   YOLO11s-P2 (제안)           │   RT-DETR-l                   │
  └──────────────────────────────┴───────────────────────────────┘

Output: figures/chapter4/F4-9_qualitative_comparison.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures" / "chapter4"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "F4-9_qualitative_comparison.png"

ORIGINAL = ROOT / "dataset_split/images/test/050720_0097.jpg"

PANELS = [
    ("YOLOv8s",
     ROOT / "results/results/yolov8s_pred_050720/050720_0097.jpg"),
    ("YOLO11s",
     ROOT / "results/results/yolo11s_pred_050720/050720_0097.jpg"),
    ("YOLO11s-P2 (제안 모형)",
     ROOT / "results/results/proposed_best_pred_050720/050720_0097.jpg"),
    ("RT-DETR-l",
     ROOT / "results/results/rtdetr_pred_050720/050720_0097.jpg"),
]

# -------- visual constants (page-friendly, monochrome) --------
ORIG_W       = 1920          # original at native width (whole image)
CELL_W       = 960           # each model panel = 50% of ORIG_W -> 2x2 grid
ORIG_LABEL_H = 110           # taller label area for top original
CELL_LABEL_H = 90            # label height under each model panel
GAP          = 22            # gap between panels
OUTER_PAD    = 30            # outer canvas padding

BG       = (255, 255, 255)
TEXT_FG  = (0,   0,   0)
BORDER   = (110, 110, 110)


def load_font(size, bold=False):
    bold_paths = [
        "C:/Windows/Fonts/malgunbd.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ]
    reg_paths = [
        "C:/Windows/Fonts/malgun.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]
    for p in (bold_paths if bold else reg_paths):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def resize_to_width(img: Image.Image, w: int) -> Image.Image:
    h = int(round(img.height * (w / img.width)))
    return img.resize((w, h), Image.LANCZOS)


def draw_centered_text(draw, x, y, w, h, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = x + (w - tw) // 2
    ty = y + (h - th) // 2 - 4
    draw.text((tx, ty), text, font=font, fill=fill)


def main():
    print("Loading source images (whole, uncropped)...")
    if not ORIGINAL.exists():
        print(f"[ERROR] missing original: {ORIGINAL}")
        return
    orig = Image.open(ORIGINAL).convert("RGB")
    orig = resize_to_width(orig, ORIG_W)
    print(f"  [OK] Original  {orig.size}")

    panels = []
    for label, path in PANELS:
        if not path.exists():
            print(f"  [MISSING] {path}")
            continue
        img = Image.open(path).convert("RGB")
        img = resize_to_width(img, CELL_W)
        panels.append((label, img))
        print(f"  [OK] {label:<24}  {img.size}")

    if len(panels) != 4:
        print(f"[ERROR] expected 4 panels, got {len(panels)}")
        return

    model_h = max(p[1].height for p in panels)

    grid_w   = CELL_W * 2 + GAP
    content_w = max(orig.width, grid_w)
    total_w  = content_w + OUTER_PAD * 2
    total_h  = (OUTER_PAD
                + ORIG_LABEL_H + orig.height + GAP * 2
                + (model_h + CELL_LABEL_H) * 2 + GAP
                + OUTER_PAD)

    canvas = Image.new("RGB", (total_w, total_h), BG)
    draw   = ImageDraw.Draw(canvas)

    # bigger, well-readable fonts
    orig_font  = load_font(54, bold=True)
    model_font = load_font(44, bold=True)

    # ---------- top: original ----------
    orig_x = (total_w - orig.width) // 2
    y      = OUTER_PAD

    draw_centered_text(draw, orig_x, y, orig.width, ORIG_LABEL_H,
                       "입력 영상 (Original)",
                       orig_font, TEXT_FG)
    y += ORIG_LABEL_H

    canvas.paste(orig, (orig_x, y))
    draw.rectangle((orig_x - 1, y - 1,
                    orig_x + orig.width, y + orig.height),
                   outline=BORDER, width=2)
    y += orig.height + GAP * 2

    # ---------- 2 x 2 grid: model predictions ----------
    grid_x0 = (total_w - grid_w) // 2
    for i, (label, img) in enumerate(panels):
        row, col = divmod(i, 2)
        x  = grid_x0 + col * (CELL_W + GAP)
        cy = y + row * (model_h + CELL_LABEL_H + GAP)

        # image
        img_x = x + (CELL_W - img.width) // 2
        img_y = cy + (model_h - img.height) // 2
        canvas.paste(img, (img_x, img_y))
        draw.rectangle((x - 1, cy - 1,
                        x + CELL_W, cy + model_h),
                       outline=BORDER, width=2)

        # label BELOW the image (cleaner, never crosses image content)
        draw_centered_text(draw, x, cy + model_h, CELL_W, CELL_LABEL_H,
                           label, model_font, TEXT_FG)

    canvas.save(OUT_PATH, "PNG", quality=95, optimize=True)
    print()
    print(f"[DONE] Saved: {OUT_PATH}")
    print(f"       Canvas: {canvas.width} x {canvas.height} px")


if __name__ == "__main__":
    main()
