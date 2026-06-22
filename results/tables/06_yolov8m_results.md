# Table 4-x: YOLOv8m Baseline Results (Apple Flower Bud Detection)

## Overall Metrics on TEST split

| Metric | Value |
|:---|---:|
| mAP@0.5      | 0.6611 |
| mAP@0.5:0.95 | 0.3630 |
| Precision    | 0.6209 |
| Recall       | 0.6579 |

## Per-Class AP@0.5

| Class | AP@0.5 |
|:---|---:|
| Dormant | 0.3200 |
| Silver Tip | 0.5362 |
| Green Tip | 0.8574 |
| Pink Cluster | 0.7648 |
| Bloom | 0.8650 |
| Petal Fall | 0.6232 |

## Hyperparameters

| Parameter | Value |
|:---|---:|
| Image size | 640 |
| Batch size | 8 |
| Epochs | 100 |
| Optimizer | auto (SGD/AdamW) |
| LR schedule | cosine + 3-epoch warmup |
| Mixed precision | True |
| Mosaic / Mixup | 1.0 / 0.10 |
| close_mosaic | 15 epochs |
| fliplr / scale | 0.5 / 0.5 |
