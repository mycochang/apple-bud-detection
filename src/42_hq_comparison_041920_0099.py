"""
HIGH-QUALITY thesis-grade qualitative comparison for 041920_0099.jpg.

Improvements over the user's draft script:
  - PIL (anti-aliased) text rendering instead of cv2.putText (pixelated)
  - Uses the *trained* RT-DETR weights, not the COCO-pretrained rtdetr-l.pt
  - Smart "bud-dense" crop region derived from the proposed model's
    predictions, padded so the crop is informative but not extreme
  - Whole-image inference at native 1920x1080, then crop the rendered
    panels (so confidence/quality stays consistent with the training
    pipeline; cropping before inference would change resolution and
    perturb scores)
  - 1 (original) on top + 2x2 grid of model predictions below
  - Page-friendly aspect ratio for a thesis A4 page
  - 300 DPI native (no resampling at print time)

Output: figures/chapter4/F4-9_qualitative_comparison.png
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO, RTDETR
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "figures" / "chapter4"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "F4-9_qualitative_comparison.png"

IMAGE_PATH = ROOT / "dataset_split/images/test/041920_0099.jpg"

MODELS = [
    ("YOLOv8s",            ROOT / "runs/train/18_yolov8s_baseline/weights/best.pt",        "yolo"),
    ("YOLO11s",            ROOT / "runs/train/19_yolo11s_baseline/weights/best.pt",        "yolo"),
    ("YOLO11s-P2 (제안 모형)", ROOT / "runs/train/22_yolo11s_p2_768_stack_seed1/weights/best.pt", "yolo"),
    ("RT-DETR-l",          ROOT / "runs/train/10_rtdetr_l/weights/best.pt",                "rtdetr"),
]

CLASS_NAMES = ["Dormant", "Silver Tip", "Green Tip",
               "Pink Cluster", "Bloom", "Petal Fall"]

# vibrant high-contrast palette (RGB)
CLASS_COLORS = [
    (255,  64,  64),   # Dormant       - red
    (255, 165,   0),   # Silver Tip    - orange
    ( 60, 220,  90),   # Green Tip     - green
    (255,  90, 200),   # Pink Cluster  - pink
    ( 80, 170, 255),   # Bloom         - blue
    (200, 110, 255),   # Petal Fall    - violet
]

CONF_THRES = 0.25
RTDETR_CONF = 0.15          # RT-DETR tends to need a lower threshold
IMG_W, IMG_H = 1920, 1080

# crop control: how tight around the bud-dense region we zoom in
CROP_PAD     = 0.10           # 10% pad around proposed model's union-of-boxes
CROP_ASPECT  = 16 / 9         # force landscape crop (panels stay landscape)
CROP_MIN_FRAC = 0.55          # crop must keep at least 55% of frame area

# render constants
PANEL_W       = 1100     # each model panel width
ORIG_W        = 2210     # top original width (= 2 model panels + gap)
ORIG_LABEL_H  = 110
CELL_LABEL_H  = 96
GAP           = 26
OUTER_PAD     = 36
BG            = (255, 255, 255)
TEXT_FG       = (0,   0,   0)
BORDER        = (110, 110, 110)
BOX_THICK     = 8


def load_font(size, bold=False):
    paths = ["C:/Windows/Fonts/malgunbd.ttf", "C:/Windows/Fonts/arialbd.ttf"] if bold \
            else ["C:/Windows/Fonts/malgun.ttf", "C:/Windows/Fonts/arial.ttf"]
    for p in paths:
        if Path(p).exists():
            try: return ImageFont.truetype(p, size)
            except Exception: pass
    return ImageFont.load_default()


def predict(weights: Path, source: np.ndarray, kind: str):
    cls = RTDETR if kind == "rtdetr" else YOLO
    model = cls(str(weights))
    conf = RTDETR_CONF if kind == "rtdetr" else CONF_THRES
    res = model.predict(source=source, conf=conf, verbose=False, imgsz=1920)[0]
    if res.boxes is None or len(res.boxes) == 0:
        return np.empty((0, 4)), np.empty((0,)), np.empty((0,), dtype=int)
    xyxy   = res.boxes.xyxy.cpu().numpy()
    confs  = res.boxes.conf.cpu().numpy()
    clsids = res.boxes.cls.cpu().numpy().astype(int)
    return xyxy, confs, clsids


def compute_crop(boxes: np.ndarray, h: int, w: int, pad: float):
    """Bud-dense crop padded to CROP_ASPECT (landscape) and clamped to
    at least CROP_MIN_FRAC of the full image area, so panels stay
    legible at thesis page size."""
    if len(boxes) == 0:
        return 0, 0, w, h
    x1 = float(boxes[:, 0].min()); y1 = float(boxes[:, 1].min())
    x2 = float(boxes[:, 2].max()); y2 = float(boxes[:, 3].max())
    bw = x2 - x1; bh = y2 - y1
    cx = (x1 + x2) / 2.0; cy = (y1 + y2) / 2.0

    # initial padded box
    bw *= (1 + 2 * pad); bh *= (1 + 2 * pad)

    # enforce landscape aspect ratio
    if bw / bh < CROP_ASPECT:
        bw = bh * CROP_ASPECT
    else:
        bh = bw / CROP_ASPECT

    # enforce minimum area
    min_area = CROP_MIN_FRAC * w * h
    if bw * bh < min_area:
        scale = (min_area / (bw * bh)) ** 0.5
        bw *= scale; bh *= scale

    # clip to image while preserving aspect
    bw = min(bw, w); bh = min(bh, h)
    if bw / bh > CROP_ASPECT:
        bw = bh * CROP_ASPECT
    else:
        bh = bw / CROP_ASPECT

    cx1 = int(round(cx - bw / 2)); cy1 = int(round(cy - bh / 2))
    cx2 = int(round(cx + bw / 2)); cy2 = int(round(cy + bh / 2))
    # shift inside frame
    if cx1 < 0: cx2 -= cx1; cx1 = 0
    if cy1 < 0: cy2 -= cy1; cy1 = 0
    if cx2 > w: cx1 -= (cx2 - w); cx2 = w
    if cy2 > h: cy1 -= (cy2 - h); cy2 = h
    cx1 = max(0, cx1); cy1 = max(0, cy1)
    return cx1, cy1, cx2, cy2


def draw_detections(img_pil: Image.Image, boxes, confs, clsids,
                    crop=None) -> Image.Image:
    """Draw thick colored boxes + crisp text labels on a PIL image.
    `crop = (x1, y1, x2, y2)` lets us pass full-image coords and have
    them translated to the cropped view's pixel space.
    """
    canvas = img_pil.copy()
    draw   = ImageDraw.Draw(canvas, "RGBA")

    # font size scales with rendered panel height (we'll be displaying
    # the panel at ~PANEL_W; render at native resolution so text stays
    # sharp under downscale)
    h_native = canvas.height
    # bigger fonts: detections are sparse so we have room
    font_main  = load_font(max(46, int(h_native * 0.055)), bold=True)
    font_small = load_font(max(36, int(h_native * 0.045)), bold=True)

    if crop is not None:
        cx1, cy1, _, _ = crop
    else:
        cx1, cy1 = 0, 0

    # Sort by y so labels stack predictably and don't pile up
    order = np.argsort(boxes[:, 1]) if len(boxes) else []
    last_bottom = -1
    for i in order:
        x1, y1, x2, y2 = boxes[i]
        x1 -= cx1; x2 -= cx1
        y1 -= cy1; y2 -= cy1
        x1, y1, x2, y2 = map(int, (x1, y1, x2, y2))

        cid = int(clsids[i])
        if 0 <= cid < len(CLASS_NAMES):
            color = CLASS_COLORS[cid]
            text  = f"{CLASS_NAMES[cid]} {confs[i]:.2f}"
        else:
            color = (180, 180, 180); text = f"#{cid} {confs[i]:.2f}"

        # box
        for k in range(BOX_THICK):
            draw.rectangle((x1 - k, y1 - k, x2 + k, y2 + k),
                           outline=color, width=1)

        # label
        tb = draw.textbbox((0, 0), text, font=font_main)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        pad_x, pad_y = 14, 10
        lx1 = x1
        ly1 = max(0, y1 - th - 2 * pad_y - 2)
        if ly1 < last_bottom:
            ly1 = last_bottom + 2
        lx2 = lx1 + tw + 2 * pad_x
        ly2 = ly1 + th + 2 * pad_y
        # solid colored chip with white text — high contrast
        draw.rectangle((lx1, ly1, lx2, ly2), fill=color + (235,))
        draw.text((lx1 + pad_x, ly1 + pad_y - 2), text,
                  font=font_main, fill=(255, 255, 255))
        last_bottom = ly2

    return canvas


def resize_to_width(img: Image.Image, w: int) -> Image.Image:
    h = int(round(img.height * (w / img.width)))
    return img.resize((w, h), Image.LANCZOS)


def draw_centered_text(draw, x, y, w, h, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((x + (w - tw) // 2, y + (h - th) // 2 - 4),
              text, font=font, fill=fill)


def draw_legend(canvas: Image.Image, x: int, y: int, w: int):
    """Compact class-color legend strip across the bottom."""
    draw = ImageDraw.Draw(canvas)
    font = load_font(28, bold=True)
    swatch = 36
    pad = 14
    inner_gap = 30
    # measure
    items_w = []
    for n in CLASS_NAMES:
        bb = draw.textbbox((0, 0), n, font=font)
        items_w.append(swatch + 10 + (bb[2] - bb[0]))
    total = sum(items_w) + inner_gap * (len(CLASS_NAMES) - 1)
    sx = x + (w - total) // 2
    sy = y + pad
    for i, name in enumerate(CLASS_NAMES):
        draw.rectangle((sx, sy, sx + swatch, sy + swatch),
                       fill=CLASS_COLORS[i], outline=(60, 60, 60), width=1)
        draw.text((sx + swatch + 10, sy + 2), name, font=font, fill=(0, 0, 0))
        sx += items_w[i] + inner_gap


def main():
    print(f"Loading source: {IMAGE_PATH}")
    src_pil = Image.open(IMAGE_PATH).convert("RGB")
    src_np  = np.array(src_pil)              # RGB for ultralytics
    H, W    = src_np.shape[:2]
    print(f"  native {W} x {H}")

    # 1) inference on full-resolution image for ALL models
    print("Running inference (full-resolution)...")
    preds = {}
    for name, path, kind in MODELS:
        print(f"  - {name}  [{kind}]")
        preds[name] = predict(path, src_np, kind)
        print(f"     detections: {len(preds[name][0])}")

    # 2) determine crop from the PROPOSED model's predictions
    p_boxes, _, _ = preds["YOLO11s-P2 (제안 모형)"]
    crop = compute_crop(p_boxes, H, W, CROP_PAD)
    cx1, cy1, cx2, cy2 = crop
    print(f"Crop region: ({cx1},{cy1})-({cx2},{cy2})  "
          f"covers {(cx2-cx1)*(cy2-cy1) / (H*W) * 100:.1f}% of frame")

    crop_pil = src_pil.crop(crop)

    # 3) render each panel at NATIVE crop resolution for sharpness
    panel_pils = {}
    for name, *_ in MODELS:
        boxes, confs, clsids = preds[name]
        # keep only boxes whose center falls inside crop, for clarity
        if len(boxes):
            cx_b = (boxes[:, 0] + boxes[:, 2]) / 2
            cy_b = (boxes[:, 1] + boxes[:, 3]) / 2
            mask = (cx_b >= cx1) & (cx_b <= cx2) & (cy_b >= cy1) & (cy_b <= cy2)
            boxes = boxes[mask]; confs = confs[mask]; clsids = clsids[mask]
        panel_pils[name] = draw_detections(crop_pil, boxes, confs, clsids,
                                           crop=crop)

    # 4) compose final figure: original (cropped, no boxes) on top,
    #    2x2 model grid below.
    orig_resized   = resize_to_width(crop_pil, ORIG_W)
    panels_resized = []
    for name, *_ in MODELS:
        panels_resized.append((name, resize_to_width(panel_pils[name], PANEL_W)))

    model_h  = max(p[1].height for p in panels_resized)
    grid_w   = PANEL_W * 2 + GAP
    content_w = max(orig_resized.width, grid_w)
    legend_h = 70

    total_w = content_w + OUTER_PAD * 2
    total_h = (OUTER_PAD
               + ORIG_LABEL_H + orig_resized.height + GAP * 2
               + (model_h + CELL_LABEL_H) * 2 + GAP
               + legend_h + OUTER_PAD)

    canvas = Image.new("RGB", (total_w, total_h), BG)
    draw   = ImageDraw.Draw(canvas)

    title_font = load_font(58, bold=True)
    label_font = load_font(46, bold=True)

    # top original label
    ox = (total_w - orig_resized.width) // 2
    y  = OUTER_PAD
    draw_centered_text(draw, ox, y, orig_resized.width, ORIG_LABEL_H,
                       "입력 영상 (Original)", title_font, TEXT_FG)
    y += ORIG_LABEL_H
    canvas.paste(orig_resized, (ox, y))
    draw.rectangle((ox - 1, y - 1,
                    ox + orig_resized.width, y + orig_resized.height),
                   outline=BORDER, width=2)
    y += orig_resized.height + GAP * 2

    # 2x2 model grid
    gx0 = (total_w - grid_w) // 2
    for i, (name, img) in enumerate(panels_resized):
        r, c = divmod(i, 2)
        x  = gx0 + c * (PANEL_W + GAP)
        cy = y + r * (model_h + CELL_LABEL_H + GAP)
        img_x = x + (PANEL_W - img.width) // 2
        img_y = cy + (model_h - img.height) // 2
        canvas.paste(img, (img_x, img_y))
        draw.rectangle((x - 1, cy - 1, x + PANEL_W, cy + model_h),
                       outline=BORDER, width=2)
        draw_centered_text(draw, x, cy + model_h, PANEL_W, CELL_LABEL_H,
                           name, label_font, TEXT_FG)

    # legend at bottom
    ly = total_h - OUTER_PAD - legend_h
    draw_legend(canvas, OUTER_PAD, ly, total_w - 2 * OUTER_PAD)

    canvas.save(OUT_PATH, "PNG", quality=95, optimize=True, dpi=(300, 300))
    print()
    print(f"[DONE] Saved: {OUT_PATH}")
    print(f"       Canvas: {canvas.width} x {canvas.height} px @ 300 DPI")
    print(f"       Print size at 300 DPI: "
          f"{canvas.width/300:.2f}\" x {canvas.height/300:.2f}\"")


if __name__ == "__main__":
    main()
