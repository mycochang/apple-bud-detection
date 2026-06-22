# Chapter 1 — Introduction

---

## §1.1  Research Background and Motivation

Apple production is one of the most economically important fruit
industries in the world, with global annual output measured in the
tens of millions of tonnes and a market value running into tens of
billions of US dollars. Within an apple orchard, however, the
profitability of a single year hinges on a remarkably narrow window
of weeks each spring. From the moment buds break dormancy until the
last petals fall, the developing tissues pass through six recognized
phenological stages, and the temperature at which each stage begins
to suffer freeze damage is dramatically different. A dormant bud can
withstand temperatures as cold as approximately minus twelve degrees
Celsius without injury. By the time the same bud reaches the petal-
fall stage roughly six weeks later, that tolerance has collapsed to
about minus one point seven degrees Celsius. A single hard frost
night during this window can erase an entire growing season's yield.

The economic stakes of frost protection are well documented. Korean
apple orchards routinely deploy combinations of overhead irrigation,
wind machines, and propane heaters during high-risk frost events,
with operating costs that can reach several hundred US dollars per
hectare per night. The protection systems work, but their efficacy
and economy depend critically on activation timing and on spatial
targeting. Activating frost protection one hour too late costs a
quarter of the crop in the most vulnerable corner of the orchard.
Activating it across the entire farm when only half the trees are
in a sensitive stage doubles the operating cost without doubling
the benefit.

The information that closes this gap is a *phenology map* — a
spatially resolved description of which buds are in which
developmental stage, updated frequently enough to capture the
day-by-day progression of bloom across the orchard. Building such
a map manually requires a person to walk every block, examine
representative trees, and record stage estimates. The labor is
substantial, the temporal resolution is poor (typically once per
week at best), and the spatial resolution is coarse (block-level
rather than tree-level). For commercial-scale orchards covering
tens or hundreds of hectares, manual scouting at the resolution
that would meaningfully inform frost protection is not feasible.

Unmanned aerial vehicles offer a path through this constraint.
A small quadcopter or fixed-wing UAV equipped with a consumer-grade
RGB camera can image an entire commercial orchard in under one hour
at ground sampling distances of one to three centimeters per pixel,
which is fine enough to resolve individual flower buds. A flight
flown three times per week through the spring produces a temporal
density of phenology observations that no manual protocol can
match. The remaining technical question is whether automated
computer vision can extract bud-level phenology labels from those
images at sufficient accuracy to support intervention decisions.

This thesis answers that question with a complete, working, end-
to-end detection framework. The framework takes raw UAV imagery
as input and produces, for every recognizable flower bud in the
image, a bounding box and a six-class phenology label drawn from
the set { Dormant, Silver Tip, Green Tip, Pink Cluster, Bloom,
Petal Fall }. The framework is designed and validated to run on
commodity laptop hardware, with deliberately modest memory and
compute budgets, so that the resulting system is reproducible,
auditable, and deployable without specialized infrastructure.

---

## §1.2  Problem Statement

The technical problem the framework addresses can be stated in
four concrete sub-problems, each of which corresponds to a
documented difficulty in agricultural object detection literature.

**Severe class imbalance.** The training distribution available
for this problem is not uniform across phenology stages. Bloom-
stage and Pink-Cluster instances are abundant — there are tens of
thousands of labeled bounding boxes of each in the dataset.
Dormant and Silver Tip instances are rare — there are only a few
hundred of each. The ratio between the most and least frequent
class is roughly eighty-six to one. Standard cross-entropy
training under such imbalance reliably under-fits the rare
classes, and the rare classes here happen to be precisely the
classes whose detection accuracy matters most for early-season
frost decisions.

**Small object scale.** A typical Dormant or Silver Tip bud
occupies a region thirty to fifty pixels across in the source
UAV imagery. At standard YOLO training resolutions and stride-
eight feature pyramids, the receptive-field region available for
predicting the smallest buds is comparable to the bud's pixel
footprint itself, leaving very little spatial context for
accurate classification. Object detection literature consistently
identifies the sub-fifty-pixel regime as the hardest scale for
single-stage detectors.

**Constrained training hardware.** The hardware budget targeted
in this thesis is a single consumer-grade laptop with six
gigabytes of GPU memory. This budget is roughly a tenth of what
research-tier accelerators typically provide, and it imposes
concrete constraints on architecture choice (parameter count,
activation memory) and on training protocol (batch size, input
resolution, gradient accumulation). The challenge is not merely
fitting the model — any modern detector fits on six gigabytes at
some configuration — but fitting the *combination* of
architectural improvements that target the rare-class and
small-object problems described above without forcing a single-
image training batch that destabilizes BatchNorm statistics.

**Reproducibility under multi-seed evaluation.** Object detection
results on smaller datasets are notoriously sensitive to random
initialization. A single-seed result that crosses any specific
target accuracy is not by itself sufficient evidence that a
methodology works; it may simply reflect a lucky initialization.
Evidence of methodological robustness requires re-execution
under multiple independent seeds and an explicit standard-
deviation reporting protocol. The framework presented here
commits to this protocol from the outset.

---

## §1.3  Research Objectives

Three concrete objectives organize the work and structure the
rest of the thesis.

**Objective 1: Design and validate a lightweight detection
architecture that addresses the rare-class small-object problem
within the six-gigabyte hardware budget.** The architecture must
be small enough to fit at a training resolution sufficient for
sub-fifty-pixel objects, must include explicit support for the
smallest object scale, and must train at a batch size that
preserves stable BatchNorm statistics. The architecture's
contribution to overall mean average precision must be
decomposable into measurable components, each independently
ablatable.

**Objective 2: Develop a deterministic training recipe that
amplifies rare-class gradients without introducing reproducibility
risks.** The training protocol must produce stable convergence
under multiple independent random seeds, must not rely on
synthetic data generation or staged self-training (both of which
are known to introduce instability on small agricultural
datasets), and must produce per-seed standard deviations on the
test metric below one percentage point.

**Objective 3: Demonstrate end-to-end reproducibility of the
complete detection pipeline on the targeted hardware, including
training, multi-seed validation, ensemble inference, and post-
processing.** Every result reported in this thesis must be
reproducible from the version-controlled scripts distributed
alongside the document, on the same hardware class, within a
total training budget bounded by what a graduate student or
small research group can afford in wall-clock terms.

---

## §1.4  Thesis Contributions

The framework develops four primary contributions, each
quantitatively validated in Chapter 4 and discussed in detail in
Chapter 5.

**Contribution C1 — A lightweight detection architecture
combining a small-variant backbone, a stride-four detection head,
and a high training resolution.** The architecture is built on
YOLO11s and modified along three orthogonal axes: a new stride-
four (P2) prediction layer is added to capture sub-fifty-pixel
buds, the training input is enlarged to seven hundred sixty-eight
pixels per side to preserve spatial fidelity for the smallest
objects, and the small-variant backbone is retained because the
medium-variant backbone does not fit the resulting memory budget
at a stable batch size. The combined architecture adds
approximately 1.2 million parameters to the baseline (a ten
percent increase) and produces measurable per-class accuracy
gains on the smallest classes.

**Contribution C2 — A deterministic imbalance-aware training
stack.** The training recipe combines a classification-loss
weight of one point five, label smoothing at zero point one, and
a cosine learning-rate schedule. These three hyperparameters are
required jointly: removing any one of them is shown empirically
to destabilize training at the small batch size that the hardware
budget mandates. The combined stack improves rare-class average
precision without synthetic data augmentation and is validated to
produce stable convergence across three independent random seeds,
with a measured standard deviation on the test mean average
precision of zero point zero zero seven seven.

**Contribution C3 — A paradigm-diverse inference ensemble.**
Predictions from the proposed CNN detector are combined with
predictions from a transformer-based detector using Weighted Box
Fusion, and the resulting fused detector is further augmented
with multi-scale test-time inference. The ensemble step is
reported with the full ablation: an all-CNN ensemble
configuration is shown to regress below the strongest single-seed
detector — an empirical finding that informs future ensemble
design — while the paradigm-diverse configuration delivers
measurable improvement.

**Contribution C4 — A documented negative result on Slicing
Aided Hyper Inference.** Two SAHI configurations were evaluated
on the proposed detector, and both regressed overall mean
average precision relative to the non-sliced inference baseline.
The failure mode is analyzed in detail (tile-boundary
fragmentation of large flower clusters), and a corrective
strategy (class-conditional slicing) is identified as the natural
next step. We document the negative result explicitly because the
failure mode is informative to other researchers attempting to
apply SAHI on UAV agricultural imagery.

The collective contribution of the thesis is a complete,
reproducible, transparently-evaluated detection framework for
apple flower bud phenology that runs end-to-end on a single
six-gigabyte consumer laptop GPU in approximately thirty GPU-
hours of total training and evaluation time.

---

## §1.5  Thesis Organization

The remaining four chapters develop and defend the framework.

**Chapter 2** reviews the technical background needed to
understand the design choices: convolutional neural networks for
object detection, the YOLO family architectures, the
transformer-based RT-DETR family, aerial agricultural object
detection literature, and the post-processing techniques used in
the inference ensemble (Weighted Box Fusion and multi-scale
test-time augmentation).

**Chapter 3** describes the dataset, the stratified random split
protocol, the proposed YOLO11s-P2-768 architecture, the
deterministic imbalance training stack, and the inference
pipeline. Each design choice is motivated against the four
sub-problems identified in §1.2.

**Chapter 4** reports experimental results. Three single-model
baselines are trained and evaluated, multi-seed stability is
quantified, a transformer reference is added for cross-paradigm
validation, two ensemble configurations are ablated, multi-scale
test-time augmentation is applied, and the SAHI negative result
is documented. The chapter ends with a discussion of the final
result interpreted on its own terms.

**Chapter 5** consolidates the lessons learned, discusses the
practical implications for orchard frost protection and for
graduate research on consumer-grade hardware, acknowledges the
limitations of the dataset and the evaluation protocol, and
identifies five concrete directions of future work.

Four appendices accompany the body of the thesis: full
hyperparameter listings (Appendix A), training loss curves
(Appendix B), confusion matrices (Appendix C), and a reproduction
guide with the exact command sequence required to reproduce every
reported result from raw data (Appendix D).
