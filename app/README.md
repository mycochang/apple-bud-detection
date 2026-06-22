# Apple Flower Bud Detector — Streamlit Demo

Interactive web application accompanying the Master's thesis
**"A Multi-Architecture Comparative Study for Apple Flower Bud Phenology
Stage Detection on Aerial Imagery"**, Honam University Graduate School,
Department of Computer Engineering.

## How to Run

From the project root (`C:\AppleBud_MasterThesis`) with the venv activated:

```powershell
.\venv\Scripts\activate
streamlit run streamlit_app/app.py
```

A browser window will open at `http://localhost:8501`.

## Features

### Tab 1 — Image Detection
- Drag-and-drop a single aerial UAV image (.jpg / .jpeg / .png)
- View original alongside the detection result
- See a per-detection table (class, confidence, bounding box coordinates)
- See a per-class count chart

### Tab 2 — Batch Detection
- Upload multiple images at once
- Get a summary table with per-class counts and inference timing for each

### Tab 3 — About
- Background, methodology, performance comparison, contribution summary

## Two Inference Modes

| Mode | Speed | Accuracy | When to Use |
|:-----|------:|---------:|:------------|
| **Quick Mode** | ~100 ms / image | best single model 0.69 mAP@0.5 | Smooth interactive demo |
| **FULL ENSEMBLE Mode** | ~1.5 s / image | thesis result 0.7209 mAP@0.5 | Reproduce final number |

Toggle in the left sidebar.

## Hardware Requirements

- NVIDIA GPU with at least 4 GB VRAM (CUDA enabled)
- Or CPU-only mode if no GPU (slower, set fallback in code)

## Files

- `app.py` — Main Streamlit application
- This README

The trained model weights are loaded from `runs/train/*/weights/best.pt`
in the project root. They must be present for the app to start.
