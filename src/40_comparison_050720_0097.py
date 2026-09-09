"""
High-clarity qualitative comparison for the thesis using a specific
test image (050720_0097.jpg). All four single models predict on the
SAME input; this composite shows the original on top + four predictions
in a 2x2 grid below. A center crop is applied so the small bounding
boxes (and the class/score labels on them) remain legible at thesis
print size.

Layout:
  ┌──────────────────────────────────────────────────────────────┐
  │ 입력 영상 (Original) — 050720_0097.jpg                         │
  │ full-width, large                                             │
  ├──────────────────────────────┬───────────────────────────────┤
  │ YOLOv8s 베이스라인              │ YOLO11s 베이스라인               │
  │ mAP@0.5 = 0.6668              │ mAP@0.5 = 0.6726              │
  ├──────────────────────────────┼───────────────────────────────┤
  │ ★ YOLO11s-P2-768-stack 제안   │ RT-DETR-l 트랜스포머             │
  │ mAP@0.5 = 0.6973              │ mAP@0.5 = 0.6914              │
  └──────────────────────────────┴───────────────────────────────┘

Output: figures/chapter4/F4-9_qualitative_comparison.png
        (overwrites the earlier val_batch-based composite)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures" / "chapter4"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "F4-9_qualitative_comparison.png"

ORIGINAL = ROOT / "dataset_split/images/test/050720_0097.jpg"

MODELS = [
    ("YOLOv8s 베이스라인  (mAP@0.5 = 0.6668)",
     ROOT / "results/results/yolov8s_pred_050720/050720_0097.jpg",
     False),
    ("YOLO11s 베이스라인  (mAP@0.5 = 0.6726)",
     ROOT / "results/results/yolo11s_pred_050720/050720_0097.jpg",
     False),
    ("★ YOLO11s-P2-768-stack 제안 모형  (mAP@0.5 = 0.6973)",
     ROOT / "results/results/proposed_best_pred_050720/050720_0097.jpg",
     True),
    ("RT-DETR-l 트랜스포머  (mAP@0.5 = 0.6914)",
     ROOT / "results/results/rtdetr_pred_050720/050720_0097.jpg",
     False),
]

# Smart center crop: keep most of the image but discard outer 7% on each
# side so the central detection-rich area fills the panel. The 050720
# capture has flower-bud clusters distributed across the frame, so a
# light crop is enough.
CROP_FRAC = 0.07   # 7% off each side
# Panel sizes (large for legibility of class+confidence text)
ORIG_W      = 1820
CELL_W      = 1100
TITLE_H     = 64
ORIG_TITLE_H = 78
GAP         = 14
OUTER_PAD   = 18

BG              = (245, 247, 252)
ORIG_TITLE_BG   = (20, 60, 110)
MODEL_TITLE_BG  = (40, 80, 130)
HERO_TITLE_BG   = (180, 50, 30)
TITLE_FG        = (255, 255, 255)
BORDER          = (180, 185, 200)
HERO_BORDER     = (180, 50, 30)


def load_font(size, bold=False):
    candidates_bold = [
        "C:/Windows/Fonts/malgunbd.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ]
    candidates_regular = [
        "C:/Windows/Fonts/malgun.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]
    for path in (candidates_bold if bold else candidates_regular):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def center_crop(img: Image.Image, frac: float) -> Image.Image:
    w, h = img.size
    dx = int(w * frac)
    dy = int(h * frac)
    return img.crop((dx, dy, w - dx, h - dy))


def resize_to_width(img: Image.Image, w: int) -> Image.Image:
    ratio = w / img.width
    h = int(round(img.height * ratio))
    return img.resize((w, h), Image.LANCZOS)


def main():
    print("Loading source images for 050720_0097.jpg...")
    if not ORIGINAL.exists():
        print(f"  [ERROR] Missing original: {ORIGINAL}")
        return
    orig = center_crop(Image.open(ORIGINAL).convert("RGB"), CROP_FRAC)
    orig = resize_to_width(orig, ORIG_W)
    print(f"  [OK] Original: {orig.width} x {orig.height}")

    panels = []
    for label, path, is_hero in MODELS:
        if not path.exists():
            print(f"  [MISSING] {path}")
            continue
        img = center_crop(Image.open(path).convert("RGB"), CROP_FRAC)
        img = resize_to_width(img, CELL_W)
        panels.append((label, img, is_hero))
        print(f"  [OK] {path.parent.name}: {img.width} x {img.height}")

    if len(panels) != 4:
        print(f"  [ERROR] Expected 4 panels, got {len(panels)}")
        return

    model_h = max(p[1].height for p in panels)

    # Canvas dimensions
    grid_w = CELL_W * 2 + GAP
    content_w = max(orig.width, grid_w)
    total_w = content_w + OUTER_PAD * 2
    total_h = (OUTER_PAD
               + ORIG_TITLE_H + orig.height + GAP * 2
               + (TITLE_H + model_h) * 2 + GAP
               + OUTER_PAD)

    canvas = Image.new("RGB", (total_w, total_h), BG)
    draw = ImageDraw.Draw(canvas)

    title_font  = load_font(30, bold=True)
    model_font  = load_font(22, bold=True)

    # ---------- Original (top, full width) ----------
    orig_x = (total_w - orig.width) // 2
    y = OUTER_PAD

    draw.rectangle((orig_x, y, orig_x + orig.width, y + ORIG_TITLE_H),
                   fill=ORIG_TITLE_BG)
    title = "입력 영상 (Original) — 050720_0097.jpg  ·  6 클래스 사과 꽃봉오리 검출 비교"
    bbox = draw.textbbox((0, 0), title, font=title_font)
    tx = orig_x + (orig.width - (bbox[2] - bbox[0])) // 2
    ty = y + (ORIG_TITLE_H - (bbox[3] - bbox[1])) // 2 - 4
    draw.text((tx, ty), title, font=title_font, fill=TITLE_FG)

    y += ORIG_TITLE_H
    canvas.paste(orig, (orig_x, y))
    # subtle border around original
    draw.rectangle((orig_x - 1, y - 1, orig_x + orig.width, y + orig.height),
                   outline=BORDER, width=2)
    y += orig.height + GAP * 2

    # ---------- 2x2 grid ----------
    grid_x0 = (total_w - grid_w) // 2
    for i, (label, img, is_hero) in enumerate(panels):
        row, col = divmod(i, 2)
        x = grid_x0 + col * (CELL_W + GAP)
        cy = y + row * (TITLE_H + model_h + GAP)

        bar_color = HERO_TITLE_BG if is_hero else MODEL_TITLE_BG
        draw.rectangle((x, cy, x + CELL_W, cy + TITLE_H), fill=bar_color)
        bbox = draw.textbbox((0, 0), label, font=model_font)
        tx = x + (CELL_W - (bbox[2] - bbox[0])) // 2
        ty = cy + (TITLE_H - (bbox[3] - bbox[1])) // 2 - 3
        draw.text((tx, ty), label, font=model_font, fill=TITLE_FG)

        img_x = x + (CELL_W - img.width) // 2
        img_y = cy + TITLE_H + (model_h - img.height) // 2
        canvas.paste(img, (img_x, img_y))

        # border (red for hero, gray otherwise)
        bcol = HERO_BORDER if is_hero else BORDER
        bw = 4 if is_hero else 2
        draw.rectangle((x - 1, cy - 1,
                        x + CELL_W, cy + TITLE_H + model_h),
                       outline=bcol, width=bw)

    canvas.save(OUT_PATH, "PNG", quality=95, optimize=True)
    print()
    print(f"[DONE] Saved composite: {OUT_PATH}")
    print(f"       Canvas: {canvas.width} x {canvas.height} px")
    print(f"       Layout: Original (top, full-width) + 4 models (2x2)")


if __name__ == "__main__":
    main()
