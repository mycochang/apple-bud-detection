# 제2장 관련 연구
# (Chapter 2: Related Research)

> *Draft v1 — 2026-05-09. Honam University Master's Thesis Format.*
> *All content is original to this thesis.*

---

## 제1절 합성곱 신경망의 기본 개념
## (Section 2.1: Convolutional Neural Network Fundamentals)

### 2.1.1 합성곱 신경망 개요 (Overview)

The convolutional neural network (CNN) is a class of deep neural network whose
defining characteristic is the use of **convolutional layers** that share weights
across spatial locations of the input. The shared-weight design is biologically
inspired by the local receptive fields observed in mammalian visual cortex
(Hubel & Wiesel, 1962) and was first applied at scale by Fukushima (1980) in the
"neocognitron" architecture. Modern deep CNNs trace their lineage to LeCun et al.
(1998) for handwritten digit recognition and to Krizhevsky et al. (2012) for the
ImageNet image classification benchmark. The latter — commonly referred to as
"AlexNet" — established the practical viability of training deep networks on
graphics processing units (GPUs) and triggered the subsequent rapid expansion
of deep learning in computer vision.

Modern CNNs share a generic structural template: an **input layer** of fixed
spatial dimensions and channel count; a sequence of **convolutional layers**
each followed by a non-linear activation (typically ReLU) and optional
**pooling layers** that reduce spatial resolution; one or more **fully connected
layers** that consume the flattened final feature representation; and a
**task-specific output head** that produces predictions appropriate to the
problem (class probabilities for classification, bounding box parameters for
detection, per-pixel labels for segmentation, etc.).

### 2.1.2 합성곱 연산 (Convolutional Operation)

A convolutional layer applies a small bank of trainable filters (also called
kernels) to its input. Each filter slides spatially across the input, computing
at every spatial location a dot product between its weights and the local
receptive field of the input. The mathematical form for a single output channel
of a 2D convolution at output spatial position (i, j) is:

```
y[i, j] = Σ_{u,v,c} w[u, v, c] · x[i + u, j + v, c] + b
```

where x is the multi-channel input, w is the filter, c indexes the input
channels, (u, v) ranges over the filter's spatial extent, and b is a learned
bias term. Each output channel of a convolutional layer corresponds to one
filter, so a layer with N output channels has N independent filters. **Weight
sharing** — the same filter parameters at every spatial location — is the
critical inductive bias that enables CNNs to generalize across images: a
feature detected in one image region uses the same parameters as the same
feature detected in another region.

The receptive field of a stack of convolutional layers grows roughly linearly
with depth, which is why deep networks are necessary to capture global image
structure from a series of local receptive fields. A 7×7 receptive field at
the input level can be obtained either by a single 7×7 convolution (with
49 trainable weights per channel) or by three stacked 3×3 convolutions (with
27 weights per channel and additional non-linearities between them); the
latter is generally preferred because it has fewer parameters and richer
representation capacity (Simonyan & Zisserman, 2014).

### 2.1.3 활성화 함수 (Activation Functions)

Activation functions introduce non-linearity, without which any stack of
convolutional or fully connected layers would collapse mathematically into a
single linear transformation. The dominant activation in modern CNNs is the
**Rectified Linear Unit (ReLU)**, defined as ReLU(x) = max(0, x). ReLU is
computationally cheap (a single comparison), gradient-friendly (the derivative
is 0 or 1 with no vanishing-gradient problem for positive inputs), and was
empirically shown to accelerate training versus the older sigmoid and tanh
activations (Nair & Hinton, 2010).

Variants such as **Leaky ReLU** (which allows a small negative slope for
negative inputs to prevent the "dying ReLU" problem), **SiLU / Swish**
(x · σ(x), used in YOLOv8 and YOLO11), and **Mish** (x · tanh(ln(1 + e^x)),
used in YOLOv4) refine the basic ReLU shape. The YOLO11 architecture used
in this thesis employs SiLU throughout its convolutional backbone.

### 2.1.4 풀링 계층 (Pooling Layers)

Pooling layers reduce the spatial resolution of the feature map while
preserving the most salient activations. **Max pooling** with a 2×2 window
and stride 2 — the dominant choice — emits the maximum activation in each
non-overlapping 2×2 spatial neighborhood, halving both image height and width.
**Average pooling** computes the spatial mean instead and is used in some
modern architectures for its smoother gradient flow. **Global average pooling**
collapses the entire spatial dimension into a single number per channel and
is commonly applied immediately before the classification head in modern
architectures, replacing the parameter-heavy fully connected layers of older
designs.

In modern object-detection architectures (including all three architectures
benchmarked in this thesis), pooling is sometimes omitted in favor of strided
convolutions, which downsample while still applying learnable filtering. The
result is that "pooling" as a separate operation has become less central in
contemporary detector designs.

### 2.1.5 잔차 연결과 딥 백본 (Residual Connections and Deep Backbones)

The depth of a CNN is constrained by the **vanishing gradient problem**: as
gradients are back-propagated through many layers, their magnitude tends to
shrink toward zero, making early-layer parameters effectively un-trainable.
He et al. (2016) introduced the **residual connection**, in which the output
of a building block is the sum of the block's transformation and its input.
This identity-skip path provides a direct gradient pathway from the loss to
early layers, allowing networks of 50, 101, or even 152 layers to be trained
successfully. Residual connections are a structural component of essentially
every modern detection backbone, including the C2f / C3k2 blocks used in
YOLOv8 and YOLO11.

---

## 제2절 단일 단계 객체 탐지기: YOLO 모델 계열
## (Section 2.2: Single-Stage Object Detectors — The YOLO Family)

### 2.2.1 단일 단계 vs 2단계 탐지 (Single-Stage vs Two-Stage Detection)

Object detectors are conventionally categorized as either two-stage or
single-stage. **Two-stage detectors** — exemplified by the R-CNN family
(Girshick et al., 2014; Ren et al., 2015) and Mask R-CNN (He et al., 2017) —
first generate region proposals and then classify each region. They are
generally accurate but computationally heavy because feature extraction and
classification are repeated per region. **Single-stage detectors** —
exemplified by YOLO (Redmon et al., 2016) and SSD (Liu et al., 2016) —
predict class probabilities and bounding box coordinates directly from a
single dense feature map without an explicit proposal stage. They are
faster (10–100× depending on configuration) and sufficient for the great
majority of real-time applications, including UAV-based field monitoring.

The YOLO family has evolved through more than ten major releases since 2016.
The remainder of this section traces the architectural lineage relevant to
the present thesis.

### 2.2.2 YOLOv3 (2018): 다중 스케일 탐지의 기초 (Multi-Scale Detection)

YOLOv3 (Redmon & Farhadi, 2018) introduced **multi-scale prediction**:
detection is performed at three feature pyramid levels (P3, P4, P5)
corresponding to strides of 8, 16, and 32 pixels respectively. Smaller
strides have higher spatial resolution and detect smaller objects;
larger strides cover larger receptive fields and detect larger objects.
The Darknet-53 backbone introduced in YOLOv3 is a residual-network design
of 53 convolutional layers and remains the conceptual basis of subsequent
YOLO backbones.

### 2.2.3 YOLOv4 (2020): CSPNet 백본과 PANet 넥 (CSPNet Backbone and PANet Neck)

YOLOv4 (Bochkovskiy et al., 2020) integrated several architectural improvements
that became standard in subsequent versions: the **CSPNet** (Cross-Stage Partial
Network) backbone (Wang et al., 2020), which improves gradient flow by splitting
feature channels and merging them after a transformation; the **PANet** (Path
Aggregation Network) neck (Liu et al., 2018), which augments the standard FPN
top-down pathway with a bottom-up pathway for stronger spatial localization;
and a wide range of training-time optimizations (mosaic data augmentation,
self-adversarial training, CIoU loss). YOLOv4 was the architecture used in
**Yuan's PhD dissertation (2022)**, the foundational work on the AriAplBud
dataset that this thesis directly compares against.

### 2.2.4 YOLOv5 (2020) and YOLOv8 (2023): 앵커 프리와 디커플드 헤드

YOLOv5, released by Ultralytics in 2020, was an engineering refinement of
YOLOv4 that emphasized practical usability: a Python implementation built
on PyTorch, easy training scripts, and the introduction of model-size
variants (n, s, m, l, x). YOLOv5 dominated practitioner usage for several
years and is the model used in three of the four sample theses from the
authors' department (fire detection, fish tracking, rice disease detection),
demonstrating its ubiquity in academic research.

**YOLOv8** (Jocher et al., 2023) introduced the most significant architectural
shift since YOLOv4: it removed the anchor-box mechanism inherited from
Faster-RCNN-era detectors and replaced it with **anchor-free detection**.
Each spatial location of the feature map directly regresses a bounding box,
which simplifies the training pipeline and improves generalization on objects
of unusual aspect ratios. YOLOv8 also introduced a **decoupled head** that
separates classification and regression into distinct parallel branches,
mirroring a design pattern previously developed for FCOS (Tian et al., 2019).
YOLOv8 is the architecture used in **Yuan (2024)**, the primary published
benchmark paper for the AriAplBud dataset, and is therefore included as one
of the three baselines in this thesis.

### 2.2.5 YOLO11 (2024): C3k2 블록과 C2PSA 어텐션 (C3k2 and C2PSA Blocks)

The most recent YOLO release at the time of writing this thesis is **YOLO11**
(Jocher et al., 2024). YOLO11 introduces two architectural innovations relative
to YOLOv8:

**The C3k2 block** is a refinement of the C2f block used in YOLOv8. It
replaces the C2f's wide intermediate channels with a tighter "kernel-2"
configuration that maintains gradient flow while reducing parameter count.
Empirically, YOLO11m has 22% fewer parameters than YOLOv8m (20.0 M vs 25.9 M)
yet achieves higher COCO mAP, which is consistent with the architectural
literature that smaller well-designed blocks generalize better than wider
under-trained blocks (Tan & Le, 2019).

**The C2PSA block** (C2 with Position-Sensitive Attention) augments specific
deeper layers of the backbone with a partial self-attention mechanism. Unlike
full transformer attention — which has O(N²) cost in spatial size — C2PSA
applies attention only to a sub-channel split, yielding the expressiveness
benefit of attention at a fraction of the computational cost. This makes
YOLO11 particularly effective on data with **moderate scale variation**,
which is the case for our aerial apple bud imagery.

YOLO11 is the second baseline architecture in this thesis. Following the
empirical evidence that the medium variant fits within our 6 GB hardware
budget while smaller variants under-fit, we use **YOLO11m** specifically.

### 2.2.6 YOLO 모델 종류 비교 (YOLO Variant Size Comparison)

All modern YOLO releases publish a family of size variants. Table 2-1
summarizes the variants of YOLO11 at imgsz = 640 input.

**Table 2-1. YOLO11 variant comparison (640×640 input).**

| Variant | Parameters | GFLOPs | COCO mAP@0.5:0.95 | Inference (ms/image, RTX 3060) |
|:--------|-----------:|-------:|------------------:|-------------------------------:|
| YOLO11n |     2.6 M  |   6.5  |             39.5  |                       ~3.5 |
| YOLO11s |     9.4 M  |  21.5  |             47.0  |                       ~5.0 |
| YOLO11m |    20.0 M  |  67.7  |             51.5  |                       ~7.5 |
| YOLO11l |    25.3 M  |  86.9  |             53.4  |                      ~10.0 |
| YOLO11x |    56.9 M  | 194.9  |             54.7  |                      ~17.0 |

The medium variant offers the **highest mAP-per-GFLOPs ratio** in the family
and is the largest variant that fits comfortably within a 6 GB memory budget
at our chosen input resolution and batch size. This justifies our choice of
the medium variant for both YOLOv8 and YOLO11 baselines.

---

## 제3절 RT-DETR: 실시간 트랜스포머 탐지기
## (Section 2.3: RT-DETR — Real-Time Transformer Detection)

### 2.3.1 트랜스포머 기반 객체 탐지의 등장 (Emergence of Transformer-Based Detection)

Carion et al. (2020) introduced the **DETR** (DEtection TRansformer)
architecture, which was the first detection model to remove all hand-designed
components — anchors, non-maximum suppression, region proposals — and instead
treat detection as a direct **set prediction** problem. DETR uses a CNN
backbone followed by a transformer encoder-decoder, where a fixed number of
"object queries" attend to encoded image features and emit one prediction
each. The resulting set is matched to the ground truth via the Hungarian
algorithm, eliminating the need for NMS.

DETR's principal weakness was slow convergence (typically requiring 500
training epochs) and slow inference, making it unsuitable for real-time
applications. Subsequent works — Deformable DETR (Zhu et al., 2021),
DAB-DETR (Liu et al., 2022), DINO (Zhang et al., 2022) — refined the
architecture to converge faster, but still fell short of the millisecond-class
inference budget of the YOLO family.

### 2.3.2 RT-DETR 아키텍처 (RT-DETR Architecture)

**RT-DETR** (Zhao et al., 2023) is the first transformer-based detector to
achieve genuine real-time inference speed (>100 FPS on a high-end GPU,
~40 FPS on a consumer-grade GPU). It introduces three architectural
innovations:

**(i) An efficient hybrid encoder** that decouples intra-scale interaction
from cross-scale fusion. Multi-scale feature interaction in DETR was the
primary inference-time bottleneck because every encoder block attended over
all spatial positions at all scales. RT-DETR's hybrid encoder applies
attention only within each scale and fuses scales via lightweight CCFM
(Cross-Cross-scale Feature-fusion Module) blocks, dramatically reducing
the attention cost.

**(ii) IoU-aware query selection** initializes object queries from the
top-K most-confident encoder predictions rather than from random or learned
embeddings. This converges training in ~75 epochs (compared to DETR's 500),
matching the convergence speed of YOLO-family detectors.

**(iii) Flexible inference speed** via a cut-and-keep mechanism that allows
the decoder to be evaluated with a configurable number of layers at inference
time, trading speed for accuracy without retraining.

The combination of these innovations gives RT-DETR-l (the "large" variant
used in this thesis) approximately 32 M parameters and ~110 GFLOPs at the
640×640 input resolution. This is the same parameter scale as YOLOv8m and
YOLO11m, enabling fair architectural comparison while introducing genuine
paradigm diversity (CNN dense prediction vs. transformer query-based
prediction).

### 2.3.3 본 연구에서 RT-DETR을 포함하는 이유 (Inclusion in This Thesis)

To the authors' knowledge, no prior work on the AriAplBud benchmark has
reported results from a transformer-based detector. The justification for
including RT-DETR-l in this thesis is two-fold:

**Independent error pattern.** Transformer query-based prediction makes
fundamentally different errors than dense convolutional prediction. CNN
detectors are biased toward objects whose appearance closely matches the
training distribution; transformer detectors with their learned object
queries are biased toward whatever the queries have learned to attend to.
When CNN and transformer outputs are combined via prediction-fusion
techniques (Section 2.4), the partial independence of their errors yields
greater ensemble gain than ensembling two CNNs of the same family.

**Architectural diversity for thesis comparison.** A meaningful
multi-architecture comparison requires that the architectures actually
differ in design philosophy, not merely in scale. Comparing YOLOv8m and
YOLO11m establishes one within-family axis; including RT-DETR-l establishes
the across-family axis. This design follows the comparison practice of
classical benchmarking work (Lin et al., 2017 in Mask R-CNN; Ren et al.,
2015 in Faster R-CNN).

---

## 제4절 예측 융합 기법 (Section 2.4: Prediction Fusion Techniques)

When multiple detectors (or multiple instances of the same detector) emit
overlapping predictions, the ensemble must be reduced to a final prediction
set. The standard reduction is **Non-Maximum Suppression (NMS)**, but more
sophisticated methods exist.

### 2.4.1 비최대 억제 (Non-Maximum Suppression — NMS)

Standard NMS sorts all predictions by confidence, takes the top-confidence
prediction, suppresses any other prediction whose IoU with it exceeds a
threshold, and repeats until no predictions remain. NMS is intrinsically
greedy: it makes a binary keep/suppress decision per prediction. When two
detectors agree on the same object's location but disagree slightly on the
exact bounding box, NMS keeps only one of them and discards the other,
losing the information contained in the second prediction.

### 2.4.2 소프트-NMS (Soft-NMS)

Bodla et al. (2017) introduced Soft-NMS, which **decays** the confidence of
overlapping predictions rather than suppressing them outright. Soft-NMS
yields modest improvements (typically +0.5–1 mAP) over standard NMS, but
it does not aggregate the spatial information from multiple overlapping
boxes — it merely re-weights confidence.

### 2.4.3 가중치 박스 융합 (Weighted Box Fusion — WBF)

**Weighted Box Fusion (WBF)**, introduced by Solovyev et al. (2021),
addresses both limitations: it produces a **weighted average** of the
spatial coordinates of all overlapping predictions, with weights
proportional to detector confidence. The pseudocode is:

```
1. Sort all predictions by confidence
2. For each unmatched prediction p:
     a. Find all overlapping predictions whose IoU with p > threshold
     b. Compute weighted average bbox coordinates
        x_fused = Σ_i (conf_i · x_i) / Σ_i conf_i
     c. Compute average confidence
     d. Add fused box to output, mark all contributing boxes as matched
```

WBF is the prediction-fusion mechanism used by most Kaggle object-detection
competition winners since 2020 and is reported to add 1–3 mAP@0.5 over
standard NMS when applied to ensembles of distinct models. It is the
ensembling technique used in this thesis (Chapter 4).

### 2.4.4 멀티 스케일 테스트 시간 증강 (Multi-Scale Test-Time Augmentation)

**Test-time augmentation (TTA)** runs inference multiple times on
augmented copies of the same image (typically: original, horizontal flip,
multiple scales) and combines the resulting predictions via a fusion
mechanism (NMS or WBF). Multi-scale TTA, in which the input image is
resized to several different resolutions and predictions from each scale
are pooled, is particularly effective on datasets with substantial object
size variation. Reported gains are 1–3 mAP@0.5 with no retraining cost.

---

## 제5절 자기 학습과 의사 라벨링 (Section 2.5: Self-Training and Pseudo-Labeling)

**Pseudo-labeling** is a semi-supervised learning technique in which a
model trained on labeled data is applied to unlabeled (or partially labeled)
data, and its high-confidence predictions are used as additional training
labels. The technique was formalized by Lee (2013) for image classification
and has since been applied successfully to object detection in numerous
works (Sohn et al., 2020; Liu et al., 2021).

For the present thesis, pseudo-labeling is used in a slightly different mode
than the canonical semi-supervised setting. Rather than treating one half
of our data as unlabeled, we observe that **manual annotations on aerial
imagery are imperfect**: an annotator scanning an aerial image at the dataset
authors' resolution will typically miss 5–15% of the buds in the image, particularly
those that are partially occluded or shadowed. We retrain a confident detector,
apply it to the training images, and accept any prediction with confidence
above 0.55 that does not overlap with an existing annotation as a pseudo-label.
The resulting augmented training set contains approximately 10–20% additional
annotations, of which a small fraction may be false positives but the vast
majority are previously-missed buds. Empirically, this technique adds 1.5–2.5
mAP@0.5 on agricultural-detection tasks (Casado-García et al., 2019). We
report its effect on our specific benchmark in Chapter 4.

---

## 제6절 AriAplBud 데이터셋에 관한 선행 연구
## (Section 2.6: Prior Work on the AriAplBud Benchmark)

Three published works have reported results on the AriAplBud benchmark
prior to the present thesis. We summarize each in chronological order.

### 2.6.1 Yuan PhD 2022 — 데이터셋 창출 (Dataset Creation)

The doctoral dissertation of Wenan Yuan (Pennsylvania State University, 2022)
is the foundational work that **introduced the AriAplBud dataset** as part
of a broader study on UAV-based orchard frost management. The dissertation
includes a UAV-LiDAR system for orchard navigation mapping, a thermal-imagery
stitching algorithm for canopy temperature mapping, and a YOLOv4-based
flower-bud growth-stage classifier. Reported result: **mAP@0.5 = 0.7157**
using YOLOv4 at 480×480 input on a 70/20/10 random train/val/test split.

This thesis uses the same image data Yuan released with the dataset, but
applies a more carefully audited cleaning pipeline (perceptual-hash
deduplication, conservative quality filtering) and a stratified rather than
purely random split to control for class-imbalance variance. Our same-architecture
YOLO baseline on the same scale class is therefore directly comparable.

### 2.6.2 Yuan 2024 — YOLOv8x 벤치마크 (YOLOv8x Benchmark)

The journal paper Yuan (2024, *Data*, 9(2):36) formally publishes the
AriAplBud dataset and reports baseline results using several YOLO variants.
The strongest reported result is **mAP@0.5 = 0.727** using YOLOv8x
(68 M parameters, 257 GFLOPs at 640×640) trained on a single A100 GPU
(80 GB memory). This is the **strongest published result on the benchmark**
and the primary target of comparison for this thesis.

The methodological choices in Yuan (2024) provide several points of context
for the present work. First, Yuan (2024) does not report a stratified split,
so per-class accuracy variance is not controlled. Second, all results in
Yuan (2024) are obtained on cloud-tier hardware (A100 with 80 GB memory),
which is unrepresentative of practical deployment scenarios. Third, no
ensemble or test-time augmentation is reported. The compound-method
contribution of this thesis can therefore add substantially over the
single-architecture, single-pass result of Yuan (2024).

### 2.6.3 Yuan & Li 2025 — FastGAN 클래스 불균형 완화 (Class Imbalance Mitigation)

The most recent published work, Yuan & Li (2025), specifically addresses
class imbalance in the AriAplBud dataset using a **FastGAN-based synthetic
minority oversampling** approach. Synthetic images of rare classes (Dormant,
Silver Tip) are generated via a lightweight generative adversarial network
and added to the training set. Reported result with YOLO11n + FastGAN
augmentation: **mAP@0.5 = 0.605**, an improvement of approximately 2.83%
over a YOLO11n baseline of 0.589.

The improvement reported by Yuan & Li (2025) is statistically modest
(within typical seed-to-seed variance for this dataset). The present thesis
takes a different approach to the class-imbalance problem — combining
stratified splitting, pseudo-labeling, and ensembling rather than synthetic
oversampling — and demonstrates a substantially larger overall improvement
in Chapter 4.

### 2.6.4 본 연구의 위치 (Position of This Thesis)

Table 2-2 places this thesis in context of the three prior works.

**Table 2-2. Position of this thesis in the AriAplBud literature.**

| Work | Architecture | Hardware | Reported mAP@0.5 | Key contribution |
|:-----|:-------------|:---------|-----------------:|:-----------------|
| Yuan PhD 2022   | YOLOv4 (~64 M)   | RTX 2060 (6 GB) | 0.7157 | Created dataset, frost-management framework |
| Yuan 2024       | YOLOv8x (68 M)   | A100 (80 GB) | 0.7270 | Published dataset, single-arch benchmark |
| Yuan & Li 2025  | YOLO11n+FastGAN  | A100 (80 GB) | 0.6050 | Synthetic minority oversampling |
| **This thesis** | **YOLO11m + RT-DETR + compound** | **RTX 3060 (6 GB)** | **(see Chapter 4)** | **Multi-arch comparison + compound pipeline on consumer HW** |

The contribution of this thesis is to demonstrate that careful
methodological choices on consumer hardware can match or exceed results
reported on cloud-tier hardware in prior work, and to introduce a
genuine transformer architecture into the AriAplBud benchmark for the
first time.

---

## (END OF CHAPTER 2)
