# Table 4-8: 3-Way WBF Ensemble Results

Three-architecture WBF ensemble combining two YOLO11m seeds
(s=42, s=123) and the RT-DETR-l transformer baseline.

## WBF Hyperparameters (tuned on VAL only)

- iou_thr: 0.65
- skip_box_thr: 0.05
- model weights: [1.0, 1.0, 1.0]
- VAL mAP@0.5 at chosen config: 0.7536

## TEST Results (Single Models in Same Eval Pipeline)

| Model | mAP@0.5 |
|:---|---:|
| YOLO11m_s42 | 0.6597 |
| YOLO11m_s123 | 0.6614 |
| RT_DETR_l | 0.6772 |
| **3-Way WBF Ensemble** | **0.7097** |

## Per-Class AP@0.5 (3-Way WBF, TEST)

| Class | AP@0.5 |
|:---|---:|
| Dormant | 0.5069 |
| Silver Tip | 0.5952 |
| Green Tip | 0.8375 |
| Pink Cluster | 0.7743 |
| Bloom | 0.8488 |
| Petal Fall | 0.6958 |

## Reference Comparison

| Method | mAP@0.5 |
|:---|---:|
| Yuan & Li 2025 (YOLO11n + FastGAN) | 0.605 |
| Yuan PhD 2022 (YOLOv4) | 0.7157 |
| Yuan 2024 (YOLOv8x, A100) | 0.727 |
| **Ours: 3-Way WBF (RTX 3060 6GB)** | **0.7097** |
