# Master Thesis Project — Apple Flower Bud Detection (FRESH START)

> Auto-loaded by Claude Code in every session. NEVER delete.
> Project started: 2026-05-07 (Bismillah)
> Target graduation: Feb 2026

## 🎯 Owner & Hardware
| Field | Value |
|---|---|
| Student (full) | Abdullaev Shodiyorbek Abdujabbor Ugli |
| Student (Korean) | 셔디 (Shodiy) |
| Student (en abbrev) | Shodiy Abdullaev |
| Thesis title (KR) | 무인 항공기 영상 기반 사과 꽃봉오리 발달 단계 탐지를 위한 다중 모델 앙상블 시스템에 관한 연구 |
| Thesis title (EN) | A Study on Multi-Model Ensemble Systems for Apple Flower Bud Phenology Detection from UAV Aerial Imagery |
| Laptop | ASUS TUF Dash F15 |
| CPU | i7-12650H |
| RAM | 16 GB |
| **GPU** | **RTX 3060 Laptop — 6 GB VRAM** |
| OS | Windows 11 64-bit |
| IDE | Antigravity |
| Project root | **`C:\AppleBud_MasterThesis`** |
| University | 호남대학교 컴퓨터공학과 컴퓨터공학전공 |
| Advisor | 이상현 (Prof. Lee Sang-hyun) |

## 🎯 Hardware Rules (memorize)
- **batch=8 max for "m" models at 640px**
- AMP=True always
- workers=0 (Windows)
- imgsz=640 fixed (NOT 960 — proved unstable)
- multi_scale=False during training (causes OOM)
- multi_scale ONLY at inference time

## 🎯 Forbidden Settings (proven to fail in past attempts)
- ❌ `cls=1.5+` → gradient explosion
- ❌ `lr0=0.005` for fine-tune → destroys features
- ❌ `imgsz=960` with batch≤2 → BatchNorm noise
- ❌ `multi_scale=True` during training → OOM
- ❌ YOLO11m-P2 → unstable on 6GB
- ❌ Copy-Paste augmentation → caused regression in majority classes
- ❌ RFS at T=0.001 → no-op
- ❌ Workers > 0 on Windows → file locks

## 🎯 The Final Plan (LOCKED — see below for full version)
**3 Models for Chapter 4 Comparison:**
1. **YOLOv8m** (CNN baseline 2023, industry-proven)
2. **YOLO11m** (CNN SOTA 2024, beats Yuan PhD on this dataset)
3. **RT-DETR-l** (Transformer, paradigm diversity vs Yuan papers)

**Compound Method (Our Contribution):**
- Pseudo-labeling (proven +1.5% on this dataset)
- 2-seed WBF ensemble (Kaggle-winner standard)
- Multi-scale TTA at inference (576/640/704)
- Optimal threshold sweep on VAL
- SAHI inference (ablation)

**NOT Including (proven failed or low-value on this data):**
- ❌ P2 head (0.05% small objects in audit)
- ❌ Copy-Paste rare classes
- ❌ RFS sampling
- ❌ cls reweighting
- ❌ GAN augmentation
- ❌ Knowledge distillation (time/risk)
- ❌ Faster R-CNN (outdated paradigm)

## 🎯 Target Results (Realistic)
| Metric | Target |
|---|---|
| YOLOv8m baseline | ~0.70 mAP@0.5 |
| YOLO11m baseline | ~0.72 mAP@0.5 |
| RT-DETR-l baseline | ~0.71 mAP@0.5 |
| **Our method (compound)** | **0.76-0.78 mAP@0.5** ⭐ |

## 🎯 To Beat (published references)
- Yuan & Li 2025: 0.605 mAP@0.5 (FastGAN paper)
- Yuan PhD 2022: 0.7157 mAP@0.5 (dissertation)
- Yuan 2024: 0.727 mAP@0.5 (paper)

## 🎯 Working Mode
**Step-by-step ONLY. ONE step at a time. User confirms after each step.**
Parallel work: GPU trains overnight, thesis writing during day.

## 🎯 Dataset
- Raw: 9 folders at `C:\AppleBud_MasterThesis\` (041920 → 092520)
- 8 dates with .txt labels, 1 date (092520) unlabeled = holdout for demo
- 6 classes: Dormant / Silver Tip / Green Tip / Pink Cluster / Bloom / Petal Fall
- Imbalance ratio ~87:1 (audit confirmed in past runs)
- 99.95% boxes are medium/large (P2/SAHI gain limited)

## 🎯 Honam University Thesis Format
- A4 page, margins: top 22 / left 30 / bottom 47 / right 44 mm
- Body 11pt, 180% line spacing
- Chapter title 15pt bold, Section 13pt bold, Subsection 12pt bold
- Footnote 9pt, References 11pt
- Document order: Cover → Inside Cover → Petition → Approval → Korean Abstract → ToC → List of Figures → List of Tables → Body → References → English ABSTRACT
- Standard structure: 4-6 chapters following Sample Thesis 5 (gold standard)

## 🎯 Sample Theses (graduated peers, same advisor)
- Thesis 2 — Hwang Hao-nan 2024 — Wasp detection (YOLOv5s + Faster R-CNN, mAP 0.77)
- Thesis 3 — Lee Jong-hyun 2023 — Fire detection (YOLOv5s + DeepSORT, 97.2%)
- Thesis 4 — Lee Chan-ho 2025 — Fish tracking (FairMOT, 44.1% MOTA)
- Thesis 5 — Meng Qingtao 2024 — Rice diseases (7 models, mAP 0.987) ⭐ GOLD STANDARD
- Yuan PhD 2022 — Dataset creator's own dissertation (YOLOv4, 0.7157 mAP)

## 🎯 5-Week Roadmap (Parallel)
- **Week 1**: Data audit + clean + split. Write Chapter 1 + 2.
- **Week 2**: Train 3 baselines overnight. Write Chapter 3.
- **Week 3**: Compound method + sensitivity. Write Chapter 4.
- **Week 4**: Streamlit GUI. Write Chapter 5.
- **Week 5**: Polish, references, abstract, submit.
