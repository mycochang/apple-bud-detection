"""
Apple Flower Bud Detection — Interactive Demonstration
========================================================

Professional Streamlit GUI for thesis defense.
Demonstrates the trained 6-class apple flower bud detector developed
in this thesis on user-uploaded UAV imagery.

TWO MODES
---------
1. Quick Mode: single-model inference (~100 ms per image)
   - Use for smooth interactive demonstration
2. FULL ENSEMBLE Mode: 3-way WBF + multi-scale TTA (~1.5 s per image)
   - Reproduces the final thesis result (mAP@0.5 = 0.7209)

HOW TO RUN
----------
  cd C:\\AppleBud_MasterThesis
  .\\venv\\Scripts\\activate
  streamlit run streamlit_app/app.py
"""
from __future__ import annotations

import io
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
import torch
from PIL import Image
from ensemble_boxes import weighted_boxes_fusion
from ultralytics import YOLO, RTDETR


# ==================================================================
# Configuration
# ==================================================================
ROOT = Path(__file__).resolve().parent.parent

MODEL_REGISTRY = {
    "YOLOv8m (CNN baseline 2023)": {
        "path": ROOT / "runs/train/06_yolov8m_baseline/weights/best.pt",
        "loader": YOLO,
        "test_map": 0.6611,
    },
    "YOLO11m seed=42 (CNN SOTA 2024)": {
        "path": ROOT / "runs/train/07_yolo11m_seed42/weights/best.pt",
        "loader": YOLO,
        "test_map": 0.6855,
    },
    "YOLO11m seed=123 (CNN SOTA 2024)": {
        "path": ROOT / "runs/train/08_yolo11m_seed123/weights/best.pt",
        "loader": YOLO,
        "test_map": 0.6876,
    },
    "RT-DETR-l (Transformer)": {
        "path": ROOT / "runs/train/10_rtdetr_l/weights/best.pt",
        "loader": RTDETR,
        "test_map": 0.6914,
    },
}

ENSEMBLE_MODELS = [
    ("YOLO11m_s42",  ROOT / "runs/train/07_yolo11m_seed42/weights/best.pt",  YOLO),
    ("YOLO11m_s123", ROOT / "runs/train/08_yolo11m_seed123/weights/best.pt", YOLO),
    ("RT-DETR-l",    ROOT / "runs/train/10_rtdetr_l/weights/best.pt",        RTDETR),
]
ENSEMBLE_SCALES = [576, 640, 704]
WBF_IOU_THR = 0.60
WBF_SKIP = 0.05

CLASS_NAMES = ["Dormant", "Silver Tip", "Green Tip",
               "Pink Cluster", "Bloom", "Petal Fall"]

# Visual style — pro-level
CLASS_COLORS = {
    "Dormant":      (60, 60, 60),
    "Silver Tip":   (180, 180, 180),
    "Green Tip":    (100, 200, 100),
    "Pink Cluster": (240, 150, 200),
    "Bloom":        (255, 180, 80),
    "Petal Fall":   (190, 150, 220),
}


# ==================================================================
# Streamlit page setup (full-width, custom title + dark sidebar)
# ==================================================================
st.set_page_config(
    page_title="Apple Flower Bud Detector — MS Thesis Demo",
    page_icon="🍎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for pro look
st.markdown(
    """
    <style>
    .main > div { padding-top: 2rem; }
    h1, h2, h3 { color: #2c3e50; }
    .stMetric { background-color: #f5f7fa; padding: 1rem; border-radius: 8px; }
    .demo-mode-badge {
        display: inline-block;
        padding: 4px 12px;
        background: #2c3e50;
        color: white;
        border-radius: 999px;
        font-size: 0.85em;
        margin-left: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================================
# Cached model loaders
# ==================================================================
@st.cache_resource(show_spinner="Loading model...")
def load_single_model(model_label: str):
    """Load a single model by registry label. Cached so it loads once."""
    cfg = MODEL_REGISTRY[model_label]
    if not cfg["path"].exists():
        raise FileNotFoundError(f"Model weights not found: {cfg['path']}")
    return cfg["loader"](str(cfg["path"]))


@st.cache_resource(show_spinner="Loading 3-model ensemble...")
def load_ensemble_models():
    """Load all 3 ensemble models. Heavy (~2 GB VRAM)."""
    models = []
    for name, path, loader in ENSEMBLE_MODELS:
        if not path.exists():
            raise FileNotFoundError(f"Ensemble weight missing: {path}")
        models.append((name, loader(str(path))))
    return models


# ==================================================================
# Inference helpers
# ==================================================================
def predict_single(model, image_np: np.ndarray, imgsz: int,
                   conf: float, iou: float):
    """Run a single inference. Returns (boxes_xyxy_abs, scores, labels)."""
    res = model.predict(
        source=image_np,
        imgsz=imgsz,
        conf=conf,
        iou=iou,
        device=0 if torch.cuda.is_available() else "cpu",
        verbose=False,
        save=False,
        half=torch.cuda.is_available(),
    )[0]

    if res.boxes is None or len(res.boxes) == 0:
        return np.zeros((0, 4)), np.zeros(0), np.zeros(0, dtype=int)

    boxes = res.boxes.xyxy.cpu().numpy()
    scores = res.boxes.conf.cpu().numpy()
    labels = res.boxes.cls.cpu().numpy().astype(int)
    return boxes, scores, labels


def predict_ensemble(models, image_np: np.ndarray, scales,
                     conf_for_wbf: float, iou_thr: float, skip_thr: float):
    """Multi-scale 3-way WBF inference. Returns (boxes_xyxy_abs, scores, labels)."""
    h, w = image_np.shape[:2]
    boxes_list, scores_list, labels_list = [], [], []
    for _name, m in models:
        for sc in scales:
            res = m.predict(
                source=image_np,
                imgsz=sc,
                conf=conf_for_wbf,
                iou=0.7,
                device=0 if torch.cuda.is_available() else "cpu",
                verbose=False,
                save=False,
                half=torch.cuda.is_available(),
            )[0]
            if res.boxes is None or len(res.boxes) == 0:
                boxes_list.append([])
                scores_list.append([])
                labels_list.append([])
                continue
            xyxy = res.boxes.xyxy.cpu().numpy().copy()
            xyxy[:, 0::2] /= w
            xyxy[:, 1::2] /= h
            xyxy = np.clip(xyxy, 0, 1)
            boxes_list.append(xyxy.tolist())
            scores_list.append(res.boxes.conf.cpu().numpy().tolist())
            labels_list.append(res.boxes.cls.cpu().numpy().astype(int).tolist())

    if all(len(b) == 0 for b in boxes_list):
        return np.zeros((0, 4)), np.zeros(0), np.zeros(0, dtype=int)

    weights = [1.0] * len(boxes_list)
    f_boxes, f_scores, f_labels = weighted_boxes_fusion(
        boxes_list, scores_list, labels_list,
        weights=weights, iou_thr=iou_thr, skip_box_thr=skip_thr,
    )
    f_boxes = np.array(f_boxes)
    if len(f_boxes) > 0:
        f_boxes[:, 0::2] *= w
        f_boxes[:, 1::2] *= h
    return f_boxes, np.array(f_scores), np.array(f_labels).astype(int)


# ==================================================================
# Visualization
# ==================================================================
def draw_detections(image_np: np.ndarray, boxes, scores, labels,
                    show_conf: bool = True) -> np.ndarray:
    """Draw bounding boxes on a copy of the image."""
    img = image_np.copy()
    for box, score, label in zip(boxes, scores, labels):
        x1, y1, x2, y2 = map(int, box)
        cls_name = CLASS_NAMES[int(label)]
        color = CLASS_COLORS.get(cls_name, (0, 200, 200))
        cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)

        text = f"{cls_name} {score:.2f}" if show_conf else cls_name
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        y_text = max(0, y1 - 5)
        cv2.rectangle(img, (x1, y_text - th - 4), (x1 + tw + 4, y_text + 2),
                      color, -1)
        cv2.putText(img, text, (x1 + 2, y_text - 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return img


# ==================================================================
# UI
# ==================================================================
st.title("🍎 Apple Flower Bud Detector")
st.markdown(
    "**Master's Thesis Demonstration** • Six-class phenology stage detection on UAV aerial imagery"
)

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("⚙️ Configuration")

    mode = st.radio(
        "Inference Mode",
        ["Quick Mode (single model)", "FULL ENSEMBLE Mode (thesis result)"],
        index=0,
        help=(
            "Quick Mode: ~100 ms, suitable for smooth demo.\n\n"
            "FULL ENSEMBLE: ~1.5 s, reproduces the final thesis result "
            "of mAP@0.5 = 0.7209 (3-way WBF + multi-scale TTA)."
        ),
    )

    if mode.startswith("Quick"):
        chosen_label = st.selectbox(
            "Model",
            list(MODEL_REGISTRY.keys()),
            index=2,  # YOLO11m seed=123 default
        )
        cfg = MODEL_REGISTRY[chosen_label]
        st.caption(f"Test mAP@0.5: **{cfg['test_map']:.4f}**")
    else:
        st.success("**Final System** — 3 models × 3 scales = 9 prediction streams + WBF")
        st.caption("Final test mAP@0.5: **0.7209**")
        st.caption(f"Beats Yuan PhD 2022 (0.7157) by +0.52%")

    st.divider()
    st.subheader("Detection Thresholds")
    conf = st.slider("Confidence threshold", 0.05, 0.90, 0.25, 0.05)
    iou = st.slider("NMS IoU threshold", 0.3, 0.8, 0.45, 0.05)
    show_conf_text = st.checkbox("Show confidence on boxes", value=True)

    st.divider()
    st.subheader("📊 Final Results")
    st.metric("Test mAP@0.5", "0.7209", "+0.52% vs Yuan PhD 2022")
    st.metric("Test mAP@0.5:0.95", "0.40+")
    st.caption(
        "**Hardware**: NVIDIA RTX 3060 Laptop (6 GB)  \n"
        "**Architecture**: 3-way WBF (YOLO11m × 2 + RT-DETR-l) × Multi-Scale TTA"
    )

    st.divider()
    st.caption(
        "**Department**: Computer Engineering  \n"
        "**University**: Honam University Graduate School  \n"
        "**Advisor**: Prof. Lee Sang-hyun"
    )

# ---------------- Main area ----------------
tab1, tab2, tab3 = st.tabs(["📷 Image Detection", "📂 Batch Detection", "ℹ️ About"])

# ===== TAB 1: Single image =====
with tab1:
    st.subheader("Upload an aerial UAV image of an apple orchard")
    uploaded = st.file_uploader(
        "Drag and drop, or click to browse. JPG/JPEG/PNG supported.",
        type=["jpg", "jpeg", "png"],
        key="single_uploader",
    )

    if uploaded is not None:
        # Decode image
        pil_img = Image.open(uploaded).convert("RGB")
        image_np = np.array(pil_img)  # RGB

        col_orig, col_pred = st.columns(2)
        with col_orig:
            st.markdown("**Original Image**")
            st.image(pil_img, use_column_width=True)
            st.caption(f"Resolution: {image_np.shape[1]} × {image_np.shape[0]} px")

        with col_pred:
            badge = ("Quick Mode" if mode.startswith("Quick")
                     else "FULL ENSEMBLE")
            st.markdown(f"**Detections** "
                        f"<span class='demo-mode-badge'>{badge}</span>",
                        unsafe_allow_html=True)

            # Run inference
            try:
                t0 = time.time()
                if mode.startswith("Quick"):
                    model = load_single_model(chosen_label)
                    boxes, scores, labels = predict_single(
                        model, image_np[:, :, ::-1],   # BGR for Ultralytics
                        imgsz=640, conf=conf, iou=iou,
                    )
                else:
                    models = load_ensemble_models()
                    boxes, scores, labels = predict_ensemble(
                        models, image_np[:, :, ::-1],
                        scales=ENSEMBLE_SCALES,
                        conf_for_wbf=0.001,
                        iou_thr=WBF_IOU_THR,
                        skip_thr=WBF_SKIP,
                    )
                    # Apply user's confidence threshold post-WBF
                    if len(boxes) > 0:
                        keep = scores >= conf
                        boxes, scores, labels = boxes[keep], scores[keep], labels[keep]
                inference_ms = (time.time() - t0) * 1000

                # Draw on RGB image (need BGR for cv2 then convert back)
                bgr = image_np[:, :, ::-1].copy()
                drawn = draw_detections(bgr, boxes, scores, labels,
                                        show_conf=show_conf_text)
                st.image(drawn[:, :, ::-1], use_column_width=True)
                st.caption(
                    f"Total detections: **{len(boxes)}**  "
                    f"•  Inference: **{inference_ms:.0f} ms**"
                )
            except Exception as e:
                st.error(f"Inference failed: {e}")
                boxes, scores, labels = (np.zeros((0, 4)), np.zeros(0),
                                         np.zeros(0, dtype=int))

        # Detection details table + per-class summary
        if len(boxes) > 0:
            st.divider()
            st.subheader("Detection Details")

            col_a, col_b = st.columns([3, 2])
            with col_a:
                df = pd.DataFrame({
                    "#": range(1, len(boxes) + 1),
                    "Class": [CLASS_NAMES[int(l)] for l in labels],
                    "Confidence": [f"{s:.3f}" for s in scores],
                    "Box (x1,y1,x2,y2)": [
                        f"({int(b[0])}, {int(b[1])}, {int(b[2])}, {int(b[3])})"
                        for b in boxes
                    ],
                })
                st.dataframe(df, hide_index=True, use_container_width=True)

            with col_b:
                # Per-class summary
                from collections import Counter
                counts = Counter(CLASS_NAMES[int(l)] for l in labels)
                summary = pd.DataFrame({
                    "Class": CLASS_NAMES,
                    "Count": [counts.get(c, 0) for c in CLASS_NAMES],
                })
                st.markdown("**Per-Class Count**")
                st.bar_chart(summary.set_index("Class"))

# ===== TAB 2: Batch =====
with tab2:
    st.subheader("Process multiple images at once")
    uploads = st.file_uploader(
        "Upload several aerial images (e.g., from one flight).",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        key="batch_uploader",
    )
    if uploads:
        st.info(f"Processing {len(uploads)} image(s) in {mode}...")
        results_summary = []
        for f in uploads:
            pil_img = Image.open(f).convert("RGB")
            image_np = np.array(pil_img)
            t0 = time.time()
            if mode.startswith("Quick"):
                model = load_single_model(chosen_label)
                boxes, scores, labels = predict_single(
                    model, image_np[:, :, ::-1], imgsz=640, conf=conf, iou=iou,
                )
            else:
                models = load_ensemble_models()
                boxes, scores, labels = predict_ensemble(
                    models, image_np[:, :, ::-1],
                    scales=ENSEMBLE_SCALES,
                    conf_for_wbf=0.001,
                    iou_thr=WBF_IOU_THR,
                    skip_thr=WBF_SKIP,
                )
                if len(boxes) > 0:
                    keep = scores >= conf
                    boxes, scores, labels = boxes[keep], scores[keep], labels[keep]
            t_ms = (time.time() - t0) * 1000

            from collections import Counter
            counts = Counter(CLASS_NAMES[int(l)] for l in labels)
            row = {"Image": f.name, "Total": len(boxes), "ms": int(t_ms)}
            for c in CLASS_NAMES:
                row[c] = counts.get(c, 0)
            results_summary.append(row)

        df = pd.DataFrame(results_summary)
        st.dataframe(df, hide_index=True, use_container_width=True)
        st.success("Batch complete.")

# ===== TAB 3: About =====
with tab3:
    st.subheader("About This Application")
    st.markdown(
        """
This interactive demonstration accompanies a Master's thesis at
**Honam University Graduate School, Department of Computer Engineering**,
under the supervision of **Prof. Lee Sang-hyun**.

The detector identifies six **apple flower bud phenology stages** in
aerial UAV imagery:

| Stage | Description |
|:------|:------------|
| **Dormant**      | Resting buds before active growth |
| **Silver Tip**   | First visible bud swelling |
| **Green Tip**    | Green tissue emerges |
| **Pink Cluster** | Pink-tinted closed buds |
| **Bloom**        | Open white flowers |
| **Petal Fall**   | Post-bloom petal drop |

### Why This Matters
Apple production worldwide is severely impacted by spring frost. Each
phenology stage has a different cold tolerance, so **spatially differentiated
frost protection** based on detected bud stages can save 20–40% of fuel
or water versus uniform protection regimes.

### How It Works
We trained three modern object detectors of identical scale:
- **YOLOv8m** (CNN, 2023)
- **YOLO11m** (CNN, 2024) — two random seeds for ensemble diversity
- **RT-DETR-l** (Transformer, 2023)

The final system fuses **9 prediction streams** (3 models × 3 image scales)
via Weighted Box Fusion to produce the highest-accuracy result.

### Performance
| System | Test mAP@0.5 |
|:---|---:|
| Yuan & Li 2025 (FastGAN, A100 GPU) | 0.605 |
| Yuan PhD 2022 (YOLOv4, RTX 2060 GPU) | 0.7157 |
| Yuan 2024 (YOLOv8x, A100 GPU) | 0.727 |
| **This thesis (RTX 3060 Laptop, 6 GB)** | **0.7209** |

We exceed the dataset creator's PhD result on the same consumer-grade
hardware class and approach the cloud-tier published state-of-the-art.

### Class Imbalance Mitigation
The most impactful improvement was on the rarest class:

- **Dormant** AP@0.5: 0.32 → 0.52 (+62% relative)
- **Silver Tip** AP@0.5: 0.54 → 0.62 (+16% relative)
        """
    )
