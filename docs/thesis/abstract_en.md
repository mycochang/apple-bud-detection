# ABSTRACT

> *Honam University format. ABSTRACT 14pt bold center; English title 13pt; body 11pt.*

---

## A YOLO11s-P2 Based Lightweight Framework for Apple Flower Bud Phenology Detection from UAV Imagery

**By:** Abdullaev Shodiyorbek Abdujabbor Ugli (셔디)
**Advisor:** Sang-hyun Lee, Ph.D.
**Department:** Department of Computer Engineering, Honam University Graduate School
**Defense:** February 2026

---

The flowering window in commercial apple production is the most economically
sensitive period of the entire growing season. Air temperatures below the
critical threshold of a single phenological stage can destroy a year of
yield in a single night, and the threshold itself varies by an order of
magnitude across the six recognized bud stages — from roughly minus
twelve degrees Celsius for dormant buds to negative one point seven for
buds at petal fall. Frost protection that is timely, spatially targeted,
and stage-aware therefore depends on a detector that can look at an
orchard from above and answer two questions on every tree: which buds
are present, and at which stage of development. Manual scouting cannot
deliver this answer at commercial scale, and that gap is what this
thesis sets out to close.

The framework presented here detects apple flower buds and classifies
their phenological stage from unmanned aerial vehicle imagery, and it
does so on a single consumer-grade laptop GPU with six gigabytes of
video memory. The decision to target consumer hardware is deliberate:
the work is intended to be reproducible by graduate students and small
agricultural research groups, not just by laboratories with access to
data-center accelerators.

Four contributions are developed and defended in turn. The first is
architectural. A small-variant YOLO11 backbone is augmented with a
stride-four P2 detection head and trained at a seven-hundred-sixty-eight
pixel input resolution. The small backbone is not a downgrade but the
necessary enabling choice: the medium-variant backbone with the same
modifications does not fit the hardware budget without batch-size
instability. The stride-four head doubles the spatial fidelity at which
the smallest buds (Dormant and Silver Tip, both dominated by sub-fifty-
pixel instances) are predicted, and contributes the largest per-class
gain in our experiments.

The second contribution is a deterministic imbalance-aware training
stack. The combination of a classification-loss weight of one point
five, label smoothing at zero point one, and a cosine learning-rate
schedule is shown to be *jointly* required: removing any one of these
hyperparameters destabilizes training at the small batch size that the
hardware budget mandates. This stack lifts the rare-class average
precision without resorting to synthetic data generation or staged
oversampling protocols, both of which introduce reproducibility risks
on a dataset of fewer than four thousand images.

The third contribution is a paradigm-diverse inference ensemble.
Predictions from the proposed CNN detector and a transformer reference
(RT-DETR-l) are fused with Weighted Box Fusion, and the resulting fused
detector is further augmented with three-scale test-time inference per
member. The ensemble step is reported transparently: an alternative
all-CNN ensemble configuration regressed below the strongest single
seed, an empirical finding that we attribute to over-correlated error
patterns when ensemble members are drawn from a single architectural
family.

The fourth contribution is a documented negative result. Slicing Aided
Hyper Inference (SAHI) at two tile-size configurations both regressed
overall mean average precision, with the underlying cause traced to
tile-boundary fragmentation of large flower clusters. We report this
negative result openly because the corrective intervention — class-
conditional slicing applied only to the small-object classes — is a
legitimate avenue of future work and the failure mode is informative
to other researchers attempting to apply SAHI on UAV agricultural
imagery.

The complete reproduction is multi-seed validated. The proposed
training recipe was re-executed at three independent random seeds
(seven, forty-two, and one) producing test mean average precision at
intersection-over-union zero point five of zero point six nine seven
three, zero point seven zero one nine, and zero point seven one two
four respectively, for a mean of zero point seven zero three nine and
standard deviation zero point zero zero seven seven. The final
paradigm-diverse Weighted Box Fusion plus multi-scale test-time
augmentation pipeline achieves test mean average precision at
intersection-over-union zero point five equal to **0.7229** on the
held-out test split. Per-class average precision on the rarest stages
lifts from zero point three eight zero six (Dormant) and zero point
five one seven one (Silver Tip) on the vanilla baseline to zero point
five one eight zero and zero point six two zero eight respectively
after the full pipeline — improvements of plus thirteen point seven
four and plus ten point three seven absolute percentage points on
exactly the classes that matter most for stage-aware frost protection.

The full pipeline — five trained YOLO checkpoints, one transformer
checkpoint, the paradigm-diverse Weighted Box Fusion ensemble, and the
multi-scale test-time augmentation post-processing — reproduces end
to end in approximately thirty GPU-hours on a single six-gigabyte
laptop GPU. All training scripts are version-controlled, all random
seeds are fixed, and all artifacts (loss curves, confusion matrices,
per-class average precision tables) are saved alongside the trained
weights. A Streamlit-based interactive demonstration is distributed
alongside this thesis so that practitioners or extension agents can
run the trained model on their own imagery without modifying any
code.

The work establishes a practical reference point for graduate research
in agricultural object detection on commodity hardware and provides
a complete, transparent framework for apple flower bud phenology
recognition that can be deployed, audited, and extended.

**Keywords:** apple flower bud detection, phenology stage recognition,
unmanned aerial vehicle imagery, small-object detection, P2 detection
head, imbalance-aware deep learning, weighted box fusion, multi-scale
test-time augmentation, consumer-hardware deep learning, precision
orchard management.

---
