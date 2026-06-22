# Data

The raw UAV imagery, the stratified train/val/test split, and the unlabeled
holdout date are **not committed to git** (size + dataset licensing). They live
locally under this directory and are excluded via `.gitignore`.

## Expected layout

```
data/
├── raw/          # 9 capture dates (041920 … 092520), images + YOLO .txt labels
├── split/        # stratified 70/15/15 split
│   ├── images/{train,val,test}/
│   └── labels/{train,val,test}/
└── holdout/      # 092520 — unlabeled date used for the live demo
```

## Classes (`nc: 6`)

| id | name |
|---:|:-----|
| 0 | Dormant |
| 1 | Silver Tip |
| 2 | Green Tip |
| 3 | Pink Cluster |
| 4 | Bloom |
| 5 | Petal Fall |

## Reproducing the split

```bash
python src/01_audit_dataset.py        # audit raw data
python src/02_deduplicate_phash.py    # remove near-duplicates (pHash)
python src/03_quality_filter.py       # drop low-quality / suspicious annotations
python src/04_stratified_split.py     # build the 70/15/15 split
```

The dataset paths are configured in [`../configs/data.yaml`](../configs/data.yaml).
