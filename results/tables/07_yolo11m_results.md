# Table 4-y: YOLO11m Baseline Results (Champion Candidate)

## Overall Metrics on TEST split

| Metric | Value |
|:---|---:|
| mAP@0.5      | 0.6855 |
| mAP@0.5:0.95 | 0.3851 |
| Precision    | 0.6561 |
| Recall       | 0.6583 |

## Per-Class AP@0.5

| Class | AP@0.5 |
|:---|---:|
| Dormant | 0.3866 |
| Silver Tip | 0.5414 |
| Green Tip | 0.8627 |
| Pink Cluster | 0.7722 |
| Bloom | 0.8809 |
| Petal Fall | 0.6691 |

## Hyperparameters (identical to YOLOv8m for fair comparison)

| Parameter | Value |
|:---|---:|
| Image size | 640 |
| Batch size | 8 |
| Epochs | 100 (patience=25) |
| Optimizer | auto (SGD/AdamW) |
| LR schedule | cosine + 3-epoch warmup |
| Mixed precision | True |
| Mosaic / Mixup | 1.0 / 0.10 |
| close_mosaic | 15 epochs |
| Random seed | 42 |
