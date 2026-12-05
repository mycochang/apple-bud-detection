"""
Combine the prediction results from all 4 single models into ONE composite
comparison image. Layout: 2 rows × 2 columns, each cell labeled with the
model name and its TEST mAP@0.5.

Output: figures/chapter4/F4-9_qualitative_comparison.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures" / "chapter4"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "F4-9_qualitative_comparison.png"

# Source predictions and labels (use same val_batch index for fair comparison)
MODELS = [
    ("YOLOv8s 베이스라인 (mAP@0.5 = 0.6668)",
     ROOT / "runs/train/18_yolov8s_baseline/val_batch1_pred.jpg"),
    ("YOLO11s 베이스라인 (mAP@0.5 = 0.6726)",
     ROOT / "runs/train/19_yolo11s_baseline/val_batch1_pred.jpg"),
    ("YOLO11s-P2-768-stack hero (mAP@0.5 = 0.6973)",
     ROOT / "runs/train/20_yolo11s_p2_768_stack_seed7/val_batch1_pred.jpg"),
    ("RT-DETR-l 트랜스포머 (mAP@0.5 = 0.6914)",
     ROOT / "runs/train/10_rtdetr_l/val_batch1_pred.jpg"),
]

# Visual parameters
CELL_W = 800          # width per panel after resize
TITLE_H = 60          # height of title bar
GAP = 10              # gap between cells
BG_COLOR = (255, 255, 255)
TITLE_BG = (40, 60, 110)     # dark blue title bar
TITLE_FG = (255, 255, 255)


def load_font(size):
    """Try common Windows fonts in order, fall back to default."""
    candidates = [
        "C:/Windows/Fonts/malgun.ttf",       # 맑은 고딕 (Korean)
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def fit_image(img: Image.Image, w: int) -> Image.Image:
    """Resize image to width w, preserve aspect ratio."""
    ratio = w / img.width
    h = int(img.height * ratio)
    return img.resize((w, h), Image.LANCZOS)


def main():
    print("Loading source prediction images...")
    panels = []
    for label, path in MODELS:
        if not path.exists():
            print(f"  [MISSING] {path}")
            continue
        img = Image.open(path).convert("RGB")
        img = fit_image(img, CELL_W)
        panels.append((label, img))
        print(f"  [OK] {path.name}  ({img.width}x{img.height})")

    if len(panels) != 4:
        print(f"ERROR: Expected 4 panels, got {len(panels)}. Aborting.")
        return

    # All resized panels should now have the same width CELL_W but different
    # heights. Find max height so cells align in 2x2 grid.
    cell_h = max(p[1].height for p in panels)

    # Compose 2x2 canvas
    total_w = CELL_W * 2 + GAP * 3
    total_h = (cell_h + TITLE_H) * 2 + GAP * 3
    canvas = Image.new("RGB", (total_w, total_h), BG_COLOR)

    title_font = load_font(22)
    overall_title_font = load_font(28)

    # Position each panel: 2 rows × 2 cols
    for i, (label, img) in enumerate(panels):
        row = i // 2
        col = i % 2
        x = GAP + col * (CELL_W + GAP)
        y = GAP + row * (cell_h + TITLE_H + GAP)

        # Draw title bar
        title_box = (x, y, x + CELL_W, y + TITLE_H)
        ImageDraw.Draw(canvas).rectangle(title_box, fill=TITLE_BG)
        draw = ImageDraw.Draw(canvas)
        # Center text in title bar
        bbox = draw.textbbox((0, 0), label, font=title_font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        tx = x + (CELL_W - text_w) // 2
        ty = y + (TITLE_H - text_h) // 2 - 2
        draw.text((tx, ty), label, font=title_font, fill=TITLE_FG)

        # Paste image below title (center vertically in cell if shorter than cell_h)
        img_x = x + (CELL_W - img.width) // 2
        img_y = y + TITLE_H + (cell_h - img.height) // 2
        canvas.paste(img, (img_x, img_y))

    canvas.save(OUT_PATH, "PNG", quality=95, optimize=True)
    print()
    print(f"[DONE] Saved: {OUT_PATH}")
    print(f"       Size: {canvas.width} x {canvas.height} px")


if __name__ == "__main__":
    main()
