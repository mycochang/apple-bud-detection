# Table 4-final: Final System (3-way WBF + Multi-Scale TTA)

3-model ensemble x 3-scale TTA = 9 prediction streams.

## Configuration

- Scales: [576, 640, 704]
- WBF iou_thr: 0.6
- WBF skip_box_thr: 0.05
- VAL mAP@0.5: 0.7643

## Final TEST Results

| Method | mAP@0.5 |
|:---|---:|
| Yuan & Li 2025 (paper) | 0.6050 |
| Yuan PhD 2022 (paper) | 0.7157 |
| Yuan 2024 (paper) | 0.7270 |
| YOLOv8m baseline (ours) | 0.6611 |
| YOLO11m s=42 (ours) | 0.6855 |
| YOLO11m s=123 (ours) | 0.6876 |
| RT-DETR-l (ours) | 0.6914 |
| 2-seed WBF (ours) | 0.6916 |
| 3-way WBF (ours) | 0.7097 |
| FINAL: 3-way WBF + multi-scale TTA ⭐ | 0.7209 |

## Per-Class AP@0.5 (Final System on TEST)

| Class | AP@0.5 |
|:---|---:|
| Dormant | 0.5177 |
| Silver Tip | 0.6238 |
| Green Tip | 0.8439 |
| Pink Cluster | 0.7816 |
| Bloom | 0.8540 |
| Petal Fall | 0.7043 |
