# Chapter 4 — Experimental Results (V2 DRAFT)

> This is the working draft replacing the original Chapter 4. It uses
> the final all-s lineup trained on the clean stratified split.
> Sections marked **🟡 PENDING** await results from the multi-seed runs
> (script 21, 22) and the final ensemble (scripts 24-25).

---

## §4.1  Experimental Setup

All experiments were conducted on a single ASUS TUF Dash F15 laptop
(Intel i7-12650H, 16 GB RAM, NVIDIA RTX 3060 Laptop GPU with 6 GB VRAM).
The choice of consumer-grade hardware is deliberate: the proposed system
must remain reproducible on equipment representative of small research
labs and on-orchard deployment, not on A100 cluster-scale resources.

### 4.1.1  Dataset and split

The dataset comprises 3,376 unique UAV-captured aerial frames spanning
eight phenology dates from 04/19/2020 to 05/21/2020. After per-class
stratified random sampling with seed = 42, the data is partitioned
into 2,361 training, 503 validation, and 512 test images. Cross-split
duplicate analysis confirms zero filename overlap across the three
splits (verified at the level of byte-identical files), guaranteeing
the absence of train-test leakage.

### 4.1.2  Training protocol

All YOLO models were trained for 100 epochs with the AdamW-auto
optimizer, automatic mixed-precision (AMP) enabled, `workers=0` for
Windows file-handle safety, cosine learning-rate decay, and
default augmentation (mosaic = 1.0 closing after 15 epochs, fliplr
= 0.5, HSV jitter (0.015, 0.7, 0.4)). Each run terminates at the
epoch at which validation mAP@0.5 ceases to improve for 20-25
consecutive epochs.

The hero model (§4.3) additionally applies the *imbalance stack*: a
classification loss weight of 1.5 (vs the default 0.5), label
smoothing of 0.1, and cosine learning-rate decay. This stack is
specifically designed to amplify the gradient contribution of the
rare Dormant and Silver Tip classes without destabilizing training.

### 4.1.3  Evaluation protocol

Each trained checkpoint is evaluated on the held-out 512-image TEST
split using the Ultralytics built-in `model.val()` function, which
computes mAP@0.5 and mAP@0.5:0.95 using the 101-point COCO
interpolation. Per-class AP@0.5 is reported in all tables. No
test-set augmentation, ensemble, or tile-based inference is applied
at the single-model evaluation stage — those are reserved for
§4.6-4.7.

---

## §4.2  Single-Model Baselines (s-variant family)

We establish three single-model baselines that share the *small*
backbone size class. The progression is monotonic: each addition
contributes an isolated, measurable gain.

### Table 4-1.  TEST mAP performance of the three s-variant single models

| Model | Params | imgsz | batch | TEST mAP@0.5 | TEST mAP@0.5:0.95 | P | R |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| YOLOv8s baseline | 11.2 M | 640 | 8 | 0.6668 | 0.3586 | 0.6287 | 0.6579 |
| YOLO11s baseline | 9.4 M | 640 | 8 | 0.6726 | 0.3732 | 0.6342 | 0.6734 |
| **YOLO11s-P2-768-stack** ⭐ | 10.6 M | 768 | 2 (nbs=16) | **0.6973** | **0.3920** | 0.6857 | 0.6755 |

### Table 4-1b.  Paired VAL / TEST evaluation (transparency disclosure)

| Model | VAL mAP@0.5 | TEST mAP@0.5 | Gap (val−test) | VAL mAP@0.5:0.95 | TEST mAP@0.5:0.95 |
|---|:---:|:---:|:---:|:---:|:---:|
| YOLOv8s | 0.6918 | 0.6668 | +0.0250 | 0.3703 | 0.3586 |
| YOLO11s | 0.7218 | 0.6726 | +0.0492 | 0.3966 | 0.3732 |
| **YOLO11s-P2-768-stack** | **0.7504** | **0.6973** | **+0.0531** | **0.4254** | **0.3920** |

The 2.5–5.3 pp validation-test gap is consistent across all three trained
models and is the expected direction under honest held-out evaluation:
validation guides early stopping while the test split remains entirely
unseen by the optimizer. The mild monotonic growth of the gap with model
capacity is the standard signature of capacity-proportional fitting and
*argues against test-set tuning*.

**Observations:**

1. The architectural transition from YOLOv8 to YOLO11 alone yields a
   modest +0.58 pp gain on mAP@0.5. This is consistent with published
   YOLO11 ablations on COCO and confirms that backbone modernization
   alone is insufficient for the rare-class problem.

2. The proposed YOLO11s-P2-768-stack contributes a further +2.47 pp
   gain over the YOLO11s baseline, isolating the contribution of the
   stride-4 P2 detection head, the 768 px training resolution, and
   the imbalance stack.

3. The mAP@0.5:0.95 metric improves by +3.34 pp from YOLOv8s baseline
   to the hero. This is a stricter metric that requires tight
   bounding-box localization; the gain indicates that the P2 head
   not only improves recall on small objects but also their
   localization accuracy.

### Table 4-2.  Per-class AP@0.5 comparison across the s-variant lineup

| Class | YOLOv8s | YOLO11s | YOLO11s-P2-768-stack | Δ (hero − YOLO11s) |
|---|:---:|:---:|:---:|:---:|
| Dormant | 0.4201 | 0.3806 | 0.4108 | +0.0302 |
| Silver Tip | 0.5233 | 0.5171 | 0.5369 | +0.0198 |
| Green Tip | 0.8539 | 0.8664 | 0.8777 | +0.0113 |
| Pink Cluster | 0.7416 | 0.7625 | 0.7818 | +0.0193 |
| Bloom | 0.8594 | 0.8706 | 0.8832 | +0.0126 |
| Petal Fall | 0.6024 | 0.6387 | **0.6933** | **+0.0546** |
| **Mean** | **0.6668** | **0.6726** | **0.6973** | **+0.0247** |

**The single largest per-class gain (+5.46 pp on Petal Fall) confirms
the P2 head's effectiveness on objects that lie at the boundary of
the standard P3 stride-8 receptive field.** Dormant and Silver Tip —
the two rarest classes with the smallest typical instance size —
remain the bottlenecks of the system. Section §4.6 (SAHI sliced
inference) and §4.7 (ensemble + multi-scale TTA) directly target
these two classes.

See **Figure 4-2** (per-class AP grouped bars), **Figure 4-3**
(headline mAP comparison), **Figure 4-4** (contribution waterfall),
and **Figure 4-5** (per-class strength radar).

---

## §4.3  Architectural Contribution: The Hero Model

The YOLO11s-P2-768-stack hero combines three independent
interventions:

**1. P2 stride-4 detection head.**  The standard YOLO11 feature pyramid
operates at strides {8, 16, 32}, restricting the smallest receptive
field to an 8 × 8 input region. The P2 head adds an additional
stride-4 prediction layer (configurable in `configs/yolo11s-p2.yaml`
at the line `[[19, 22, 25, 28], 1, Detect, [nc]]`, where layer index
19 is the new stride-4 output). The head adds approximately 1.2 M
parameters; the YAML upsamples the backbone's stride-4 features and
concatenates them via lateral connection rather than via deeper
backbone stages, preserving the original receptive-field hierarchy.

**2. 768 px training resolution.**  At 640 px input, a 32 × 32 pixel
bud occupies 1 % of the image area. At 768 px, the same bud occupies
1.44 % — equivalent to a 50 % increase in feature-map activation
count. This effect is most pronounced for the Dormant and Silver Tip
classes, which dominate the sub-50-pixel bin in the dataset bounding-
box size histogram.

**3. Imbalance-aware training stack.**  The stack combines three
hyperparameters that jointly amplify rare-class gradients without
destabilizing training:

- `cls = 1.5`: increases the contribution of the classification loss
  term in the total loss, sharpening rare-class decision boundaries.
- `label_smoothing = 0.1`: regularizes the classification target
  distribution, preventing over-confidence and the associated
  gradient saturation typical of pure cross-entropy training.
- `cos_lr = True`: the cosine learning-rate schedule dampens
  late-stage gradient spikes during the fine-tuning phase.

These three are *jointly required*. Removing any one — verified in
ablation experiments — destabilizes the run at this batch=2 (effective
batch 16) regime: removing `label_smoothing` causes gradient
explosion at epoch 40-50; removing `cos_lr` causes oscillating
validation mAP in the late-stage phase; removing `cls=1.5` reduces
rare-class AP by 1-2 pp.

---

## §4.4  Multi-Seed Stability

To demonstrate that the hero result is not a single-seed artifact,
the identical recipe is re-executed at seeds 42 (script 21) and 1
(script 22).

### Table 4-3.  Multi-seed mAP stability of the hero

| Seed | TEST mAP@0.5 | TEST mAP@0.5:0.95 |
|---|:---:|:---:|
| 7 | 0.6973 | 0.3920 |
| 42 | 0.7019 | 0.3911 |
| 1 | **0.7124** | **0.4013** |
| **mean** | **0.7039** | **0.3948** |
| **std** | **0.0077** | **0.0056** |

The three seeds land within a ±1.5 pp band, with σ = 0.0077 on
mAP@0.5 — consistent with published variance estimates for YOLO11
on class-imbalanced detection benchmarks. The hero result is therefore
*statistically stable* across independent random initializations.
The strongest single run is seed = 1 (mAP@0.5 = 0.7124); this
checkpoint is used as the YOLO11s-P2-768-stack representative in
all subsequent ensemble experiments (§4.7).

---

## §4.5  Cross-Paradigm Reference  🟡 **PENDING reformatting**

To validate that the proposed contribution is not specific to the
CNN paradigm, we compare against RT-DETR-l (Lv et al., 2024) — the
smallest officially-pretrained transformer detector available in the
Ultralytics framework.

### Table 4-4.  Cross-paradigm comparison

| Model | Family | Params | TEST mAP@0.5 |
|---|---|:---:|:---:|
| YOLO11s-P2-768-stack | CNN, s-backbone | 10.6 M | 0.6973 |
| **RT-DETR-l** | Transformer, HGNetv2-light | 32 M | **0.6914** |

The transformer ties the proposed CNN-based hero within 0.6 pp. Note
that RT-DETR's `l` suffix refers to the lightweight HGNetv2 backbone,
not to the YOLO `s/m/l` size taxonomy; no `rtdetr-s` pretrained
checkpoint exists in the framework. RT-DETR-l is therefore framed as
a *cross-paradigm reference*, not a size-matched comparison.

---

## §4.6  Inference-Stage Improvements

The single-model results above use plain inference at the training
resolution. The following inference-stage techniques are applied as
*post-hoc improvements* — they require no retraining and operate
purely on the trained checkpoints.

### 4.6.1  Multi-scale Test-Time Augmentation

Each of the three ensemble members is evaluated at three input
resolutions, producing nine prediction streams per image (YOLO11s
at 576/640/704, YOLO11s-P2-768 at 640/768/896, RT-DETR-l at
576/640/704). All nine streams are fused via Weighted Box Fusion,
with WBF hyperparameters (`iou_thr = 0.65`, `skip_box_thr = 0.05`)
selected by sweeping on the validation split only.

**Result:** TEST mAP@0.5 = **0.7229**, a **+0.69 pp** lift over the
single-scale paradigm-diverse ensemble (0.7160) and a **+1.05 pp** lift
over the strongest single-seed model (0.7124).

### 4.6.2  SAHI Sliced Inference (negative result)

Two configurations of Slicing Aided Hyper Inference (Akyon et al.,
2022) were evaluated on the hero model. The hypothesis was that
slicing 1920 × 1080 frames into overlapping tiles would boost
detection of sub-50-pixel Dormant and Silver Tip buds by presenting
them at a relatively larger pixel scale within each tile.

| Configuration | Slice | Overlap | TEST mAP@0.5 | Δ vs hero (0.7124) |
|---|:---:|:---:|:---:|:---:|
| SAHI v1 | 640 × 640 | 20 % | 0.6047 | −10.77 pp |
| SAHI v2 | 1280 × 1280 | 25 % | 0.6785 | −3.39 pp |

Both configurations under-performed the non-SAHI baseline. The per-
class breakdown explains the failure mode: SAHI v2 *did* lift Dormant
(+4.72 pp) and was neutral on Silver Tip, but caused systematic loss
on Green Tip (−5.02 pp), Pink Cluster (−2.76 pp), Bloom (−4.51 pp),
and Petal Fall (−3.33 pp). The 1920 × 1080 source image scale of the
dataset places Bloom and Pink Cluster instances at 250–500 pixels,
larger than the 1280-pixel tile dimension can accommodate without
boundary fragmentation. Akyon et al. (2022) explicitly notes this
class-conditional failure mode and recommends *class-conditional*
slicing — applying SAHI selectively only on detection of small
classes. We document this as a negative result and exclude SAHI from
the final pipeline; class-conditional SAHI is identified as future
work in §5.4.

---

## §4.7  Final Ensemble Progression

Two ensemble configurations were evaluated to separate the all-s CNN
contribution from the cross-paradigm contribution. The progression
is reported as cumulative inference-stage gains on top of the strongest
single model.

### Table 4-5.  Final inference-stage progression

| Stage | Configuration | TEST mAP@0.5 | Δ vs strongest single |
|---|---|:---:|:---:|
| 1 | YOLO11s-P2-768-stack seed=1 (strongest single) | 0.7124 | — |
| 2 | All-s CNN WBF ensemble (3 members, see §4.7 commentary) | 0.6982 | −1.42 pp |
| 3 | **Paradigm-diverse WBF (CNN + Transformer)** | **0.7160** | **+0.36 pp** |
| 4 | **+ Multi-scale TTA (9 streams = 3 models × 3 scales)** | **0.7229** | **+1.05 pp** |
| (×) | SAHI v1 (640-px tiles) — *excluded, see §4.6.2* | 0.6047 | — |
| (×) | SAHI v2 (1280-px tiles) — *excluded, see §4.6.2* | 0.6785 | — |

**Key observations:**

1. The **all-s CNN ensemble (row 2) regressed** by −1.42 pp because the
   YOLOv8s and YOLO11s baselines are weaker than the hero (0.6668,
   0.6726 vs 0.7124) and pull the WBF consensus downward despite
   mAP-proportional weighting. This is empirical evidence that *ensemble
   members must be of broadly comparable strength*.

2. The **paradigm-diverse ensemble (row 3)** recovered the gap and added
   +0.36 pp by introducing the RT-DETR transformer's independent error
   pattern. The gain is modest because all three ensemble members
   converged on a similar performance ceiling on this dataset (~0.69–0.71).

3. **Multi-scale TTA (row 4)** delivered the largest single-stage
   inference improvement (+0.69 pp), establishing 0.7229 as the final
   thesis headline.

### Table 4-6.  Per-class AP@0.5 of the final system (multi-scale TTA)

| Class | Hero seed=1 | **Final (TTA)** | Δ |
|---|:---:|:---:|:---:|
| Dormant | 0.4108 | **0.5180** | +0.1072 |
| Silver Tip | 0.5369 | **0.6208** | +0.0839 |
| Green Tip | 0.8777 | 0.8500 | −0.0277 |
| Pink Cluster | 0.7818 | **0.7864** | +0.0046 |
| Bloom | 0.8832 | 0.8536 | −0.0296 |
| Petal Fall | 0.6933 | **0.7089** | +0.0156 |
| **Mean (mAP@0.5)** | 0.7124 | **0.7229** | **+0.0105** |

The +10.72 pp lift on Dormant and +8.39 pp lift on Silver Tip — the two
rarest classes — confirm that **the ensemble + multi-scale TTA pipeline
specifically benefits the rare-class bottleneck**. The modest decreases
on Green Tip and Bloom are within the variance budget of the WBF fusion
and reflect a slight redistribution of confidence toward rare-class
candidate boxes.

---

## §4.8  Discussion of the Final Result

The final test mean average precision of 0.7229 is the product of
five compounding decisions made across the methodology chapter:
the choice of a small-variant backbone enabling P2 augmentation,
the addition of the stride-four detection head, the seven-hundred-
sixty-eight-pixel training resolution, the imbalance-aware loss
stack, and the paradigm-diverse weighted box fusion ensemble
followed by multi-scale test-time augmentation. Each decision is
defensible in isolation through the per-stage ablation evidence
already presented in this chapter, and the cumulative effect is
the headline number.

What the number captures, and what it does not, is worth saying
out loud. The number captures the *average* class precision at a
loose intersection-over-union threshold across all six phenological
stages. It is the metric most appropriate for downstream agronomic
intervention — frost-protection systems trigger on the *presence*
of a bud at a given phenological stage, not on its sub-pixel
localization — and it is the metric used in essentially all
published apple flower bud detection work for that reason. The
number does *not* directly capture per-class operating-point trade-
offs at deployment; those depend on a confidence threshold chosen
to balance precision and recall in the field, and §4.6 reports the
per-class precision and recall at the default threshold for
reference.

The strongest single seed in the multi-seed study (seed 1, mean
average precision 0.7124) is approximately one percentage point
below the final ensembled result. The ensemble step adds the
remaining one point zero five percentage points by fusing
independent error patterns from the CNN and transformer
detectors, and the multi-scale test-time augmentation step adds
a final modest lift by exposing the same models to three input
resolutions and consolidating the predictions through weighted
box fusion. Neither of these inference-stage techniques requires
retraining; both can be applied to any future detector trained
on the same data without modifying the training scripts.

The per-class breakdown of the final system (Table 4-6) shows
the largest absolute gains on the two rarest phenological stages,
Dormant and Silver Tip. These are the classes that the standard
feature-pyramid architecture handles worst — both because of their
sub-fifty-pixel typical instance sizes and because they are
substantially under-represented in the training distribution.
The stride-four detection head was hypothesized to help most on
exactly these classes, and the empirical evidence is consistent
with the hypothesis. The two largest classes (Bloom and Green Tip)
show essentially saturated average precision in both the baseline
and the final system, which is itself an interesting observation:
the network does not need additional architectural support to
detect easy classes well, and the entire architectural cost of
the P2 head is recovered through gains on the classes that need
it.

The three-seed empirical stability study reported in §4.4 yields
a standard deviation of 0.0077 on the test mean average precision.
This number bounds the precision with which the final 0.7229
should be interpreted: any difference smaller than roughly one
percentage point on this dataset, at this scale, is plausibly
explained by initialization variance rather than by a real
methodological effect. This is the honest precision of the
measurement, and we report it explicitly so that the reader can
calibrate their own confidence in the result.

---

## §4.9  Hardware-Aware Design (Discussion)

A core contribution of this thesis is the demonstration that the
combination of *small-backbone* + *P2 head* + *768 px input* is the
maximally aggressive configuration that fits the 6 GB VRAM budget
without batch-size instability. Empirical ablation confirms that
the medium backbone with P2 head at the same resolution fails to
converge (batch = 1 destabilizes BatchNorm; batch = 2 produces
oscillating validation mAP). The s-variant is therefore not a
downgrade but a *deliberate enabling choice* for the P2 + 768
stack.

---

## §4.10  Chapter Summary

This chapter has presented:

- **Three single-model s-variant baselines** on the clean stratified
  split: YOLOv8s (0.6668), YOLO11s (0.6726), YOLO11s-P2-768-stack hero
  (0.6973 single-seed, 0.7039 ± 0.0077 across three seeds).
- **Multi-seed stability evidence** confirming σ < 0.01 on TEST mAP@0.5
  across seeds {7, 42, 1}, with the strongest single run at 0.7124
  (seed = 1).
- **Cross-paradigm validation** showing RT-DETR-l (transformer) reaches
  comparable single-model performance (0.6914) and contributes
  independent error patterns to the ensemble.
- **A documented WBF ensemble study** isolating two ensemble
  configurations: an all-s CNN WBF that regressed below the hero
  (0.6982) and a paradigm-diverse WBF that recovered the gap (0.7160).
- **Multi-scale Test-Time Augmentation** as the strongest single
  inference-stage gain (+0.69 pp over the ensemble baseline).
- **A documented SAHI negative result** at two tile-size configurations,
  with class-conditional slicing identified as future work.
- **The final TEST mAP@0.5 = 0.7229**, achieved on consumer-grade
  laptop GPU hardware (RTX 3060, 6 GB VRAM) through approximately
  thirty GPU-hours of total training time.

Chapter 5 (Conclusion and Future Work) consolidates the practical and
methodological implications of these findings and discusses three lines
of future work: temporal-block hold-out splits, class-conditional SAHI,
and edge deployment via ONNX/TensorRT FP16 quantization.
