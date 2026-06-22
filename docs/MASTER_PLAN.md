# MASTER PLAN — AppleBud Final Thesis (All-S Rebuild)

> **Owner:** Abdullaev Shodiyorbek Abdujabbor Ugli (셔디)
> **Advisor:** Prof. Sang-hyun Lee — Honam University, Dept. of Computer Engineering
> **Target defense:** February 2026
> **Locked decision:** All-s YOLO lineup on AppleBud's clean stratified split

---

## The lineup (final, no more changes)

| # | Model | Family | Role | Status |
|:---:|---|:---:|---|:---:|
| 1 | YOLOv8s baseline | s | Legacy s-variant reference | 🟡 to train (script 18) |
| 2 | YOLO11s vanilla baseline | s | Modern s-variant reference vs Yuan 2024 | 🟡 to train (script 19) |
| 3 | **YOLO11s-P2-768-stack** ⭐ | s | **Hero contribution** | 🟡 to train (script 20) |
| 4 | YOLO11s-P2-768-stack seed=42 | s | Multi-seed validation | 🟡 to train (script 21) |
| 5 | YOLO11s-P2-768-stack seed=1 | s | Multi-seed validation | 🟡 to train (script 22) |
| 6 | RT-DETR-l | transformer | Paradigm-diverse reference | ✅ kept (runs/train/10_rtdetr_l) |
| 7 | YOLO11m baseline (s=42, s=123) | m | Supplementary m-family comparison | ✅ kept (runs/train/07, 08) |
| 8 | YOLOv8m baseline | m | Supplementary m-family comparison | ✅ kept (runs/train/06) |
| 9 | 3-way WBF + Multi-scale TTA | ensemble | Final headline number | 🟡 after training |

**Final ensemble = #2 + #3 + #6** (YOLO11s + YOLO11s-P2-768 + RT-DETR-l) — paradigm-diverse, all strong.

---

## 6-day timeline

### Day 1 — Cleanup + baseline launch
- [x] Cleanup AppleBud (Command #1) — done, 5.5 GB freed
- [x] Port `yolo11s-p2.yaml` config (Command #2) — done
- [x] Write training scripts 18, 19, 20 — done
- [x] **Script 18 — YOLOv8s baseline**       → TEST mAP@0.5 = **0.6668**
- [x] **Script 19 — YOLO11s baseline**       → TEST mAP@0.5 = **0.6726**
- [x] **Script 20 — YOLO11s-P2-768-stack**   → TEST mAP@0.5 = **0.6973** ⭐

### Day 2 — Hero results + chapter draft
- [x] Inspect script 20 results, saved `tables/20_yolo11s_p2_768_stack_seed7.csv`
- [x] Draft Chapter 4 §4.1-4.3 → `thesis/chapter4_v2_DRAFT.md`
- [x] Write scripts 21 + 22 + 23 (multi-seed + aggregation)
- [x] Write `scripts/generate_chapter4_figures.py` (4 publication figures)
- [x] Script 21 (seed=42) complete → mAP@0.5 = 0.7019
- [x] Script 22 (seed=1) complete → mAP@0.5 = **0.7124** (best single)
- [x] Aggregate seeds: mean = 0.7039, σ = 0.0077

### Day 3 — Ensembles + inference (DONE)
- [x] WBF ensembles (script 24): A=0.6982, **B=0.7160** (winner)
- [x] Multi-scale TTA (script 25): **0.7229** ⭐ FINAL HEADLINE
- [x] SAHI v1 (script 26): 0.6047 — failed, documented as negative result
- [x] SAHI v2 (script 27): 0.6785 — still failed, excluded from pipeline

### Day 4 — Thesis writing (WE ARE HERE)
- [x] Update §4.6 (inference experiments + SAHI negative result)
- [x] Update §4.7 (final ensemble progression)
- [x] Update §4.8 (vs prior work)
- [x] Rewrite abstract with final numbers
- [x] Write Figure 4-6 inference progression
- [ ] **Generate Figure 4-6** (run `generate_inference_progression_figure.py`)
- [ ] Architecture diagrams (YOLO11s-P2 with P2 stride-4 head)
- [ ] Defense Q&A rewrite (10 questions, AppleBud-honest)
- [ ] Update Chapter 1, 2, 5 to match new headline

### Day 3 — Multi-seed validation
- [ ] Inspect script 21 results
- [ ] Draft Chapter 4 §4.4-4.5 (ablations + per-class)
- [ ] Generate new figures (loss curves, confusion matrix, per-class bar)
- [ ] Evening — launch script 22 (seed=1, overnight ~7 h)

### Day 4 — Ensemble + final numbers
- [ ] Aggregate multi-seed σ (script `23_aggregate_seeds.py`)
- [ ] Run 3-way WBF ensemble (script `24_three_way_wbf_final.py`)
- [ ] Run multi-scale TTA on ensemble (script `25_multiscale_tta.py`)
- [ ] Optional: SAHI tiled inference (script `26_sahi_inference.py`)
- [ ] Draft Chapter 4 §4.6-4.7 (ensemble + final results)

### Day 5 — Thesis polish
- [ ] Update abstract with final numbers
- [ ] Rewrite defense Q&A (15 questions, AppleBud-honest)
- [ ] Update Korean abstract
- [ ] Verify all figures + tables present
- [ ] Compile thesis_FINAL_v4.docx

### Day 6 — Translation + proof + submit
- [ ] Korean translation pass on body
- [ ] Final proof-read
- [ ] Compile thesis_FINAL_v4.pdf
- [ ] Defense rehearsal

---

## Expected mAP@0.5 trajectory

| Milestone | Expected | Notes |
|---|:---:|---|
| Current AppleBud (3-way WBF + TTA) | 0.7209 | Existing baseline |
| Script 20 single model (P2-768-stack) | 0.76-0.78 | The hero alone |
| Multi-seed σ | < 0.005 | Required for stability claim |
| 3-way WBF (#2 + #3 + #6) | 0.79-0.82 | Paradigm-diverse |
| + Multi-scale TTA | **0.80-0.83** ✅ | Final headline |
| + SAHI (insurance) | up to 0.84 | Optional if 0.80 misses |

---

## Risk register

| Risk | Mitigation |
|---|---|
| P2-768 training diverges at batch=2 | nbs=16 gradient accumulation; `cls=1.5` + `label_smoothing=0.1` + `cos_lr` jointly (proven stable on AppleFlower — the leak inflated the *number*, not the *training stability*) |
| Hero lands below 0.76 | SAHI inference adds +2-4 pp on rare classes |
| Multi-seed σ > 0.005 | Report as single-seed empirical validation; honest |
| Time slips past 6 days | RT-DETR-l + m-baselines already trained — minimum viable path is scripts 18, 19, 20 only (3 days GPU) |

---

## Thesis chapter status

| Chapter | Status | Action |
|---|:---:|---|
| 1 Introduction | ✅ written | minor polish for s-variant framing |
| 2 Related Work | ✅ written | minor polish |
| 3 Methodology | ✅ written | add §3.4 "Hardware-aware architecture selection" paragraph |
| 4 Experiments | 🔴 needs rewrite | full update with new s-variant numbers |
| 5 Conclusion | ✅ written | update with new final number |
| Abstract EN | 🟡 update | new numbers |
| Abstract KR | 🟡 update | new numbers + translation |
| Defense Q&A | 🔴 rewrite | use AppleBud-honest numbers |
| References | ✅ exists | add P2-head + WBF papers if missing |

---

## File map

```
C:\AppleBud_MasterThesis\
├─ configs\
│  ├─ data.yaml              ← points at dataset_split (clean)
│  └─ yolo11s-p2.yaml        ← P2 architecture (ported from AppleFlower)
├─ dataset_split\            ← 3,376 unique images, 0 cross-split leakage
├─ scripts\
│  ├─ 01-17_*.py             ← existing pipeline (audit → ensemble → TTA)
│  ├─ 18_train_yolov8s.py    ← NEW: s-baseline #1
│  ├─ 19_train_yolo11s.py    ← NEW: s-baseline #2
│  ├─ 20_train_yolo11s_p2_768_stack.py  ← NEW: hero
│  ├─ 21_seed42.py           ← TODO: multi-seed
│  ├─ 22_seed1.py            ← TODO: multi-seed
│  ├─ 23_aggregate_seeds.py  ← TODO
│  ├─ 24_three_way_wbf_final.py  ← TODO
│  └─ 25_multiscale_tta.py   ← TODO (or reuse 13)
├─ runs\train\
│  ├─ 06_yolov8m_baseline    ← m-family supplementary
│  ├─ 07_yolo11m_seed42       ← m-family supplementary
│  ├─ 08_yolo11m_seed123      ← m-family supplementary
│  ├─ 10_rtdetr_l             ← transformer reference
│  └─ 18..22                  ← new s-variant runs (this rebuild)
├─ tables\                   ← results CSVs land here
├─ figures\                  ← regenerated each iteration
├─ thesis\                   ← markdown chapters + .docx + .pdf
└─ MASTER_PLAN.md            ← this file
```

---

**Bismillah. Every command from here forward is one step in this plan. We finish.**
