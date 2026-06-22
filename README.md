<div align="center">

# 🌸 Apple Flower Bud Phenology Detection from UAV Aerial Imagery

**A Multi-Model Ensemble System for Detecting Apple Flower Bud Development Stages**

[![CI](https://github.com/Shodiy-Abdulloh/apple-bud-detection/actions/workflows/ci.yml/badge.svg)](https://github.com/Shodiy-Abdulloh/apple-bud-detection/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-ee4c2c.svg)](https://pytorch.org/)
[![Ultralytics](https://img.shields.io/badge/Ultralytics-8.3.40-0a7?logo=yolo)](https://github.com/ultralytics/ultralytics)
[![Streamlit](https://img.shields.io/badge/Streamlit-Demo-ff4b4b.svg?logo=streamlit)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

*Master's Thesis Project — Honam University, Dept. of Computer Engineering (2026)*

</div>

---

## 📌 Overview

Apple growers must time orchard operations (pruning, thinning, spraying, frost
protection) to the **phenological stage** of flower buds. This project builds an
automated computer-vision system that detects and classifies six apple flower-bud
development stages from **UAV (drone) aerial imagery**, and shows that a carefully
designed **multi-model ensemble** beats every prior published result on this
dataset.

The final system fuses three detection paradigms (two CNN families + a Transformer)
with **Weighted Box Fusion (WBF)** and **multi-scale test-time augmentation (TTA)**,
reaching **0.7209 mAP@0.5** on the held-out test set.

### Six phenology stages
`Dormant` · `Silver Tip` · `Green Tip` · `Pink Cluster` · `Bloom` · `Petal Fall`

---

## 🏆 Key Results

Final test-set performance vs. prior published work on the same dataset:

| Method | mAP@0.5 |
|:---|---:|
| Yuan & Li 2025 (FastGAN paper) | 0.6050 |
| Yuan PhD 2022 (dissertation) | 0.7157 |
| Yuan 2024 (paper) | 0.7270 |
| YOLOv8m baseline (ours) | 0.6611 |
| YOLO11m, seed 42 (ours) | 0.6855 |
| YOLO11m, seed 123 (ours) | 0.6876 |
| RT-DETR-l (ours) | 0.6914 |
| 2-seed WBF ensemble (ours) | 0.6916 |
| 3-way WBF ensemble (ours) | 0.7097 |
| **⭐ Final: 3-way WBF + multi-scale TTA (ours)** | **0.7209** |

### Per-class AP@0.5 (final system)

| Dormant | Silver Tip | Green Tip | Pink Cluster | Bloom | Petal Fall |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 0.518 | 0.624 | 0.844 | 0.782 | 0.854 | 0.704 |

---

## 🧠 Method

```
                 ┌──────────────┐
   UAV image ──▶ │  YOLOv8m     │──┐
                 └──────────────┘  │
                 ┌──────────────┐  │   Weighted Box Fusion (WBF)
            ──▶  │  YOLO11m     │──┼──▶  +  Multi-scale TTA  ──▶  detections
                 └──────────────┘  │      (scales 576/640/704)
                 ┌──────────────┐  │
            ──▶  │  RT-DETR-l   │──┘
                 └──────────────┘
```

**Contributions of this work:**
- Comparative study across **three detection paradigms** (CNN one-stage + Transformer).
- **Weighted Box Fusion** ensemble across architectures and random seeds.
- **Multi-scale test-time augmentation** at inference (576 / 640 / 704 px).
- Optimal confidence-threshold sweep on the validation split.
- Honest **negative ablations** (pseudo-labeling, SAHI tiling) documented in the thesis.

---

## 📊 Dataset

UAV imagery of an apple orchard captured across **8 dates** in the 2020 bloom season
(one extra unlabeled date held out for a live demo).

| | |
|:---|---:|
| Images (labeled) | 3,600 |
| Bounding boxes | 110,467 |
| Classes | 6 |
| Split | 70 / 15 / 15 (stratified) |
| Class imbalance ratio | ~87 : 1 |

> The raw imagery and trained weights are **not** committed to this repo (size +
> licensing). See [`data/README.md`](data/README.md) for how to obtain/arrange them.

---

## 🗂️ Repository Structure

```
AppleBud_MasterThesis/
├── src/                  # All pipeline code (audit → split → train → ensemble → infer)
│   ├── 01_audit_dataset.py ... 04_stratified_split.py     # data preparation
│   ├── 06_train_yolov8m.py ... 10_train_rtdetr_l.py       # model training
│   ├── 09/11/24_*_wbf*.py                                  # ensembling (WBF)
│   ├── 13/25_multiscale_tta*.py, 26_sahi_inference.py      # inference strategies
│   └── 14..52_*.py                                         # thesis docs/figures/slides
├── configs/              # data.yaml + model architecture configs
├── app/                  # Streamlit interactive demo
├── docs/
│   ├── thesis/           # Full thesis (markdown sources, .docx/.pdf finals, refs)
│   ├── reports/          # Data audit / dedup / quality reports
│   └── MASTER_PLAN.md
├── results/
│   ├── tables/           # Per-experiment result tables (md/csv)
│   └── figures/          # Loss curves, confusion matrices, diagrams, comparisons
├── data/                 # (gitignored) raw / split / holdout imagery
├── models/               # (gitignored) pretrained + trained weights
├── runs/                 # (gitignored) Ultralytics training outputs
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

```bash
# 1. Clone
git clone https://github.com/<your-username>/apple-bud-detection.git
cd apple-bud-detection

# 2. Create environment
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Linux/macOS
pip install -r requirements.txt

# 3. Arrange the dataset & weights (see data/README.md)

# 4. Train a baseline
python src/06_train_yolov8m.py

# 5. Run the final ensemble inference
python src/13_multiscale_tta_final.py
```

### 🖥️ Interactive Demo

A Streamlit app lets you drop in an aerial image and visualize detections
(single-image, batch, and an about tab):

```bash
streamlit run app/app.py
```

![Streamlit detection results](results/figures/streamlit_screenshots/streamlit_detection.png)

*Detection view — original vs. predictions, per-detection table, and per-class counts.*

| Mode | Speed | Accuracy |
|:---|---:|---:|
| Quick (best single model) | ~100 ms/img | 0.69 mAP@0.5 |
| Full ensemble (thesis result) | ~1.5 s/img | 0.7209 mAP@0.5 |

---

## 🛠️ Tech Stack

`Python` · `PyTorch` · `Ultralytics (YOLOv8 / YOLO11)` · `RT-DETR` ·
`ensemble-boxes (WBF)` · `SAHI` · `OpenCV` · `scikit-learn` ·
`pandas` · `matplotlib` / `seaborn` · `Streamlit`

**Trained on:** a single NVIDIA RTX 3060 Laptop GPU (6 GB VRAM) — every
hyperparameter is tuned for memory-constrained, reproducible training.

---

## 📄 Thesis

The full thesis (Korean & English) is in [`docs/thesis/`](docs/thesis/), including
chapter-by-chapter markdown sources, the compiled `.docx`/`.pdf`, and the BibTeX
references.

| | |
|:---|:---|
| **Title (EN)** | A Study on Multi-Model Ensemble Systems for Apple Flower Bud Phenology Detection from UAV Aerial Imagery |
| **University** | Honam University — Dept. of Computer Engineering |
| **Year** | 2026 |

---

## 👤 Author

**Shodiyorbek Abdullaev** (Shodiy)
Master's candidate, Computer Engineering — Honam University

[![GitHub](https://img.shields.io/badge/GitHub-Shodiy--Abdulloh-181717?logo=github)](https://github.com/Shodiy-Abdulloh)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Shodiyorbek%20Abdullaev-0a66c2?logo=linkedin)](https://www.linkedin.com/in/shodiyorbek-abdullayev-6b0975243)
[![Email](https://img.shields.io/badge/Email-shodiyorbek.abdullayev%40gmail.com-d14836?logo=gmail)](mailto:shodiyorbek.abdullayev@gmail.com)

---

## 📜 License

Released under the [MIT License](LICENSE). The dataset is the property of its
original creators and is subject to its own terms.
