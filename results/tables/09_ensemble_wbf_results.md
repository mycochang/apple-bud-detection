# Table 5: Two-Seed WBF Ensemble

Two YOLO11m models were trained with identical hyperparameters but different random seeds (42, 123) and combined via Weighted Box Fusion (WBF). WBF parameters were tuned on the VAL split (selection criterion: mAP@0.5:0.95) and locked before final TEST evaluation.

## VAL Sweep (selection on mAP@0.5:0.95)

| iou_thr | skip_box_thr | VAL mAP@0.5 | VAL mAP@0.5:0.95 | |
|:---:|:---:|:---:|:---:|:---|
| 0.50 | 0.001 | 0.7282 | 0.4040 |  |
| 0.50 | 0.01 | 0.7360 | 0.4103 |  |
| 0.55 | 0.001 | 0.7312 | 0.4077 |  |
| 0.55 | 0.01 | 0.7376 | 0.4125 |  |
| 0.60 | 0.001 | 0.7345 | 0.4108 |  |
| 0.60 | 0.01 | 0.7393 | 0.4150 |  |
| 0.65 | 0.001 | 0.7393 | 0.4164 |  |
| 0.65 | 0.01 | 0.7406 | 0.4181 | **SELECTED** |

*Selected configuration: iou_thr=0.65, skip_box_thr=0.01, equal weights [1, 1].*

## TEST Comparison vs. Single Models and Prior Work

| Model | TEST mAP@0.5 | TEST mAP@0.5:0.95 |
|:---|---:|---:|
| YOLOv8m baseline (script 06)        | 0.6611 | — |
| YOLO11m seed=42 (script 07)         | 0.6731 | 0.3786 |
| YOLO11m seed=123 (script 08)        | 0.6764 | 0.3841 |
| **WBF ensemble (seed42 + seed123)** | **0.6916** | **0.3980** |
| Yuan & Li 2025 (paper)              | 0.6050 | — |
| Yuan PhD 2022                       | 0.7157 | — |
| Yuan 2024 (paper)                   | 0.7270 | — |

## Per-Class AP@0.5 on TEST (Ensemble)

| Class | AP@0.5 |
|:---|---:|
| Dormant | 0.3989 |
| Silver Tip | 0.5512 |
| Green Tip | 0.8677 |
| Pink Cluster | 0.7738 |
| Bloom | 0.8804 |
| Petal Fall | 0.6773 |
