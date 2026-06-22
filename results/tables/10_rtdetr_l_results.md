# Table 4-z: RT-DETR-l Baseline (Transformer Architecture)

Real-Time DEtection TRansformer, large variant. Provides architectural
paradigm diversity (transformer vs CNN-only YOLO) for thesis comparison.

## Overall Metrics on TEST split

| Metric | Value |
|:---|---:|
| mAP@0.5      | 0.6914 |
| mAP@0.5:0.95 | 0.3817 |
| Precision    | 0.6944 |
| Recall       | 0.6733 |

## Per-Class AP@0.5

| Class | AP@0.5 |
|:---|---:|
| Dormant | 0.4494 |
| Silver Tip | 0.5519 |
| Green Tip | 0.8456 |
| Pink Cluster | 0.7572 |
| Bloom | 0.8753 |
| Petal Fall | 0.6691 |

## Hyperparameters

| Parameter | Value |
|:---|---:|
| Architecture | RT-DETR-l (transformer encoder-decoder) |
| Image size | 640 |
| Batch size | 4 (smaller than YOLO due to transformer cost) |
| Epochs | 100 (patience=25) |
| Optimizer | auto (AdamW with tuned lr) |
| LR schedule | cosine + 3-epoch warmup |
| Mixed precision | True |
| Random seed | 42 |
