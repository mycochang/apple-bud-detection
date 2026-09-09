"""
Advanced qualitative comparison composite (5-panel layout):

  ┌──────────────────────────────────────────────────────┐
  │              GROUND TRUTH (Original + 6 classes)     │
  │              full-width, large                       │
  └──────────────────────────────────────────────────────┘
  ┌────────────────────────┬────────────────────────────┐
  │ YOLOv8s 베이스라인       │ YOLO11s 베이스라인           │
  │ mAP@0.5 = 0.6668       │ mAP@0.5 = 0.6726           │
  ├────────────────────────┼────────────────────────────┤
  │ YOLO11s-P2-768 hero ★   │ RT-DETR-l 트랜스포머         │
  │ mAP@0.5 = 0.6973       │ mAP@0.5 = 0.6914           │
  └────────────────────────┴────────────────────────────┘

This shows the input data (with GT labels showing all 6 classes) plus
each of the 4 models' predictions for direct visual comparison.

Output: figures/chapter4/F4-9_qualitative_comparison.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures" / "chapter4"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "F4-9_qualitative_comparison.png"

# Use val_batch1 across all models (same input images, different predictions)
GT_PATH = ROOT / "runs/train/18_yolov8s_baseline/val_batch1_labels.jpg"

MODELS = [
    ("YOLOv8s 베이스라인  (mAP@0.5 = 0.6668)",
     ROOT / "runs/train/18_yolov8s_baseline/val_batch1_pred.jpg"),
    ("YOLO11s 베이스라인  (mAP@0.5 = 0.6726)",
     ROOT / "runs/train/19_yolo11s_baseline/val_batch1_pred.jpg"),
    ("★ YOLO11s-P2-768-stack hero  (mAP@0.5 = 0.6973)",
     ROOT / "runs/train/20_yolo11s_p2_768_stack_seed7/val_batch1_pred.jpg"),
    ("RT-DETR-l 트랜스포머  (mAP@0.5 = 0.6914)",
     ROOT / "runs/train/10_rtdetr_l/val_batch1_pred.jpg"),
]

# Visual constants
GT_WIDTH = 1700               # GT panel target width
CELL_W = 850                  # Each model panel width
TITLE_H = 55                  # Title bar height
GT_TITLE_H = 70               # GT title (slightly larger)
GAP = 12                      # Gap between cells
BG = (245, 247, 252)          # Light off-white background
GT_TITLE_BG = (20, 60, 110)   # Dark navy for GT
MODEL_TITLE_BG = (40, 80, 130)
HERO_TITLE_BG = (180, 50, 30) # Red for hero
TITLE_FG = (255, 255, 255)
LEGEND_BG = (252, 252, 252)
LEGEND_FG = (40, 40, 60)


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
    candidates = candidates_bold if bold else candidates_regular
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def resize_to_width(img: Image.Image, w: int) -> Image.Image:
    ratio = w / img.width
    h = int(img.height * ratio)
    return img.resize((w, h), Image.LANCZOS)


def main():
    print("Loading source images...")
    if not GT_PATH.exists():
        print(f"  [ERROR] GT missing: {GT_PATH}")
        return
    gt = Image.open(GT_PATH).convert("RGB")
    gt = resize_to_width(gt, GT_WIDTH)
    print(f"  [OK] GT: {gt.width} x {gt.height}")

    panels = []
    for label, path in MODELS:
        if not path.exists():
            print(f"  [MISSING] {path}")
            continue
        img = Image.open(path).convert("RGB")
        img = resize_to_width(img, CELL_W)
        panels.append((label, img, "hero" in label.lower() or "P2-768" in label))
        print(f"  [OK] {path.parent.name}/{path.name}: {img.width} x {img.height}")

    if len(panels) != 4:
        print(f"  [ERROR] Expected 4 model panels, got {len(panels)}")
        return

    model_h = max(p[1].height for p in panels)

    # Compose canvas
    total_w = max(gt.width, CELL_W * 2 + GAP * 3) + GAP * 2
    total_h = (GAP + GT_TITLE_H + gt.height + GAP +
               TITLE_H + model_h + GAP +
               TITLE_H + model_h + GAP + GAP)

    canvas = Image.new("RGB", (total_w, total_h), BG)
    draw = ImageDraw.Draw(canvas)

    # ---------- GT title bar ----------
    title_font = load_font(28, bold=True)
    model_font = load_font(20, bold=True)
    legend_font = load_font(16)

    gt_x = (total_w - gt.width) // 2
    y = GAP

    # GT title bar
    draw.rectangle((gt_x, y, gt_x + gt.width, y + GT_TITLE_H),
                   fill=GT_TITLE_BG)
    gt_title = "정답 라벨 (Ground Truth) — 사과 꽃봉오리 6 클래스 인스턴스"
    bbox = draw.textbbox((0, 0), gt_title, font=title_font)
    tx = gt_x + (gt.width - (bbox[2] - bbox[0])) // 2
    ty = y + (GT_TITLE_H - (bbox[3] - bbox[1])) // 2 - 4
    draw.text((tx, ty), gt_title, font=title_font, fill=TITLE_FG)

    y += GT_TITLE_H
    canvas.paste(gt, (gt_x, y))
    y += gt.height + GAP

    # ---------- 2x2 model grid ----------
    grid_w = CELL_W * 2 + GAP
    grid_x0 = (total_w - grid_w) // 2

    for i, (label, img, is_hero) in enumerate(panels):
        row = i // 2
        col = i % 2
        x = grid_x0 + col * (CELL_W + GAP)
        cy = y + row * (TITLE_H + model_h + GAP)

        # Title bar
        bar_color = HERO_TITLE_BG if is_hero else MODEL_TITLE_BG
        draw.rectangle((x, cy, x + CELL_W, cy + TITLE_H), fill=bar_color)
        bbox = draw.textbbox((0, 0), label, font=model_font)
        tx = x + (CELL_W - (bbox[2] - bbox[0])) // 2
        ty = cy + (TITLE_H - (bbox[3] - bbox[1])) // 2 - 3
        draw.text((tx, ty), label, font=model_font, fill=TITLE_FG)

        # Image
        img_x = x + (CELL_W - img.width) // 2
        img_y = cy + TITLE_H + (model_h - img.height) // 2
        canvas.paste(img, (img_x, img_y))

    canvas.save(OUT_PATH, "PNG", quality=95, optimize=True)
    print()
    print(f"[DONE] Saved composite: {OUT_PATH}")
    print(f"       Canvas: {canvas.width} x {canvas.height} px")
    print(f"       Layout: GT (top, full-width) + 4 models (2x2 below)")


if __name__ == "__main__":
    main()
