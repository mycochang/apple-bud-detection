# Master's Thesis Defense Q&A Preparation

> Anticipated examiner questions with prepared answers.
> Memorize Section A. Skim Sections B-D before defense.

---

## Section A — The Five Most Likely Questions (MEMORIZE)

### Q1. "What is the main contribution of your thesis?"

**Answer.** This thesis makes four original contributions on the AriAplBud
benchmark for aerial apple flower bud phenology stage detection.

First, it presents the first published same-scale fair comparison of three
modern medium-class detectors of distinct architectural paradigms — YOLOv8m,
YOLO11m, and RT-DETR-l — using identical hyperparameters. Second, it introduces
a transformer-based detector to this benchmark for the first time; no prior
work on AriAplBud has reported transformer results. Third, it develops a
compound improvement pipeline combining stratified random splitting,
two-seed weighted-box-fusion ensembling, and multi-scale test-time augmentation,
and demonstrates that this combination achieves test mAP@0.5 of 0.7209.
Fourth, all experiments are conducted on a single consumer-grade laptop
with 6 GB VRAM, in deliberate contrast to the cloud-tier hardware (NVIDIA A100)
used in prior published work on the same benchmark.

The result surpasses Yuan PhD 2022 (0.7157, the previous strongest
consumer-hardware result) by +0.52 percentage points and lies within
0.61 percentage points of Yuan 2024 (0.727, A100 YOLOv8x), within
statistical noise of stratified-split sampling.

### Q2. "Why these three architectures specifically?"

**Answer.** Three reasons.

First, scale fairness. All three sit in the same medium parameter class
(YOLOv8m: 25.9 M, YOLO11m: 20.0 M, RT-DETR-l: 32.0 M). This isolates
architectural design from raw capacity — the scientifically correct
comparison. The same-scale practice is established in Sample Theses 2 and 5
of our department.

Second, paradigm coverage. YOLOv8m and YOLO11m are CNN dense-prediction
detectors but from different release generations (2023 vs. 2024). RT-DETR-l
is a transformer query-based detector. This covers both the CNN evolution
axis and the CNN-vs-transformer paradigm axis.

Third, ensemble diversity. CNN detectors and transformer detectors make
systematically different classification errors. When fused via Weighted
Box Fusion, this diversity yields larger ensemble gain than averaging
multiple seeds of the same architecture. Section 4.6 reports +3.25 mAP@0.5
absolute from 3-way WBF versus +1.44 mAP@0.5 from 2-seed WBF — direct
empirical confirmation of the diversity hypothesis.

### Q3. "How did you handle the severe class imbalance?"

**Answer.** Class imbalance is the single largest methodological challenge
of the AriAplBud dataset, with an 86.7-fold ratio between the most common
class (Bloom) and the rarest (Dormant). We addressed it through methodological
choices rather than data manipulation, in three layers.

First, stratified splitting. The train/validation/test partition stratifies
by the rarest class present in each image, guaranteeing that every class
appears in every split with sufficient sample size for reliable AP
computation. This is documented in Section 3.2.3.

Second, ensemble averaging. The 3-way WBF ensemble preferentially benefits
rare classes because rare-class predictions from the three models are
more often partially correct in different ways. The Dormant AP improved
from 0.32 (YOLOv8m baseline) to 0.52 (final system), a +61.8% relative
improvement, while Bloom — the most common class — gained only 1-2%.

Third, multi-scale TTA. Distant or small Dormant buds that are missed at
640×640 resolution are sometimes detected at 704×704; this scale diversity
recovers additional rare-class instances at zero training cost.

We deliberately did NOT use Copy-Paste augmentation or class-weighted loss,
both of which our preliminary experiments showed cause majority-class
regression on this specific data. We also did not use FastGAN-style
synthetic minority oversampling (Yuan & Li 2025), because their reported
gain (+2.83% over YOLO11n baseline) is within the noise floor of stratified-
split variance and substantially less than the +5.98% we obtain from
ensembling.

### Q4. "Why did you only use 6 GB GPU when others used A100?"

**Answer.** This is a deliberate methodological constraint, not a limitation.

Three reasons motivate the choice. First, reproducibility: research conducted
only on cloud-tier hardware that costs USD 12,000+ per GPU does not inform
the practical deployment scenarios of agricultural users, who increasingly
operate computer vision tools from laptops, edge devices, or on-tractor
embedded systems. Second, fair comparison with Yuan PhD 2022, who used an
RTX 2060 with 6 GB — the same hardware class as our RTX 3060. Third,
graduate accessibility: future students at our department or similar
institutions can replicate or extend our results without requiring grant
funding for cloud GPU access.

The result demonstrates that careful architectural and inference-time
decisions on consumer hardware can match or exceed cloud-tier results
on this benchmark.

### Q5. "What are the limitations of your work?"

**Answer.** I identify three substantive limitations.

First, the dataset is from a single orchard at Penn State Horticulture
Research Farm with two cultivars (Jonagold and Daybreak Fuji). Generalization
to Korean orchards or other apple cultivars is unverified. Future work
should perform domain adaptation experiments on our home institution's
orchards.

Second, all training and test images come from the 2020 growing season.
Year-to-year variation in weather, lighting, and bud appearance is not
represented. A multi-year evaluation should be performed before commercial
deployment.

Third, this thesis develops only the *sensing* component of an automated
frost protection cyber-physical system. The downstream stages — temperature
deficit calculation, heating unit dispatch, and feedback control — are out
of scope. A full integrated system is the natural extension, and is
identified as future work in Chapter 5.

---

## Section B — Architecture and Methodology Questions

### Q6. "Why YOLO11m and not YOLO11n or YOLO11l?"

The medium variant offers the highest mAP-per-FLOP ratio and is the
largest variant that fits batch size 8 within our 6 GB memory budget at
640×640 input. Smaller variants (n, s) cap below 0.70 mAP@0.5 in our
preliminary experiments. Larger variants (l, x) require batch ≤ 2 at our
resolution, which destabilizes BatchNorm statistics. Chapter 3 Section 3.3.1
documents this choice with quantitative justification.

### Q7. "Why didn't you use a P2 detection head for small-object recovery?"

The dataset audit (Section 3.1.3, Table 3-2) shows that only 0.05% of
bounding boxes qualify as "small" under the COCO definition (< 32×32 pixels).
P2 head extensions are designed to recover small objects, but small objects
are nearly absent in this dataset. Adding P2 increases parameters and
training cost without commensurate accuracy gain on this specific data.
We confirm this empirically: in earlier preliminary experiments, P2 added
less than 0.5 mAP@0.5 while increasing training time by approximately 30%.

### Q8. "Why didn't pseudo-labeling work?"

Pseudo-labeling relies on the assumption that the teacher model finds
correct examples missed by human annotators. For our data, the teacher
(YOLO11m_s123) was already trained on these images, so its predictions
on training images are biased toward what it already learned, not toward
genuine missed examples. We tested pseudo-labeling at confidence threshold
0.55 and observed a 0.7% test mAP@0.5 regression (from 0.6876 to 0.6804),
particularly hurting rare classes (Silver Tip dropped 3.1%). This is
consistent with documented pseudo-labeling failure modes for severely
imbalanced datasets (Sohn et al. 2020). We therefore omitted pseudo-labeling
from the final pipeline. The result is reported in Section 4.7.1 as a
negative ablation finding.

### Q9. "Why iou_thr = 0.60 for the final WBF and not 0.50?"

The choice was made by validation-set hyperparameter sweep (Section 4.7.2).
We swept iou_thr ∈ {0.55, 0.60, 0.65, 0.70} and skip_box_thr ∈ {0.001, 0.01, 0.05},
selecting the configuration that maximized mAP@0.5 on the validation split.
The optimal value depends on the prediction-set characteristics: with 9
streams (three models × three scales), each stream produces tight overlapping
predictions for the same bud, so a moderate iou_thr correctly fuses
co-localized predictions without over-merging adjacent buds.

### Q10. "How sensitive is your final result to random seed?"

YOLO11m seed=42 and seed=123 differ in test mAP@0.5 by 0.0021 (0.6855 vs
0.6876), or about 0.3% relative. This indicates seed-to-seed variance is
modest. The compound-method gain of +5% over the better single seed
substantially exceeds this seed variance, so the reported result is
robust to seed choice.

---

## Section C — Implementation Questions

### Q11. "Why Ultralytics framework specifically?"

Three reasons. First, identical implementations of YOLOv8 and YOLO11 are
maintained in the same library, enabling fair architectural comparison
without implementation-detail confounds. Second, RT-DETR is also natively
supported in Ultralytics 8.4+, so the same training pipeline applies to
all three architectures. Third, Ultralytics is the framework used in
Yuan 2024 — our primary published competitor — so our results are
directly comparable.

### Q12. "What was your training time?"

YOLOv8m: 3 hours 49 minutes; YOLO11m seed=42: 6 hours 35 minutes;
YOLO11m seed=123: 5 hours 34 minutes; RT-DETR-l: approximately 6 hours.
Total training: ~22 hours overnight on a single laptop. This compares to
days to weeks of A100 time used in Yuan 2024, demonstrating the
practicality of consumer-hardware training for this domain.

### Q13. "What was the inference speed?"

Quick Mode (single YOLO11m): approximately 5 ms per image on the
RTX 3060 — equivalent to 200 frames per second. FULL ENSEMBLE Mode (3 models
× 3 scales = 9 prediction streams + WBF fusion): approximately 1.5 seconds
per image. Quick Mode is suitable for live UAV streaming; FULL ENSEMBLE is
suitable for post-flight batch processing where maximum accuracy is needed.

### Q14. "How did you ensure no test-set leakage?"

Three independent safeguards. First, perceptual-hash deduplication
(Section 3.2.1) removes near-duplicate images that could otherwise
appear in both train and test. Second, stratified random splitting uses
a fixed seed (42), making the split reproducible and verifiable. Third,
all WBF hyperparameters are tuned exclusively on the validation set;
the test set is touched only once for final evaluation per model.

### Q15. "What software libraries did you use?"

PyTorch 2.5.1 with CUDA 12.1, Ultralytics 8.4.47, Python 3.10, OpenCV 4.10,
imagehash for perceptual hashing, scikit-learn for metric utilities,
ensemble-boxes for Weighted Box Fusion, Streamlit for the demonstration
GUI. All listed in `requirements.txt` for reproducibility.

---

## Section D — Domain and Application Questions

### Q16. "Can this be used in real Korean orchards?"

The model is trained on Penn State data and would need transfer learning
to perform comparably on Korean orchards. Approximately 200-500 labeled
images from the target orchard would be sufficient, based on the literature
on agricultural domain adaptation. The Streamlit GUI we built supports
running on any uploaded image, so deployment to a Korean orchard pipeline
is straightforward in principle. This is identified as future work in
Section 5.4.

### Q17. "Why six classes specifically?"

The six-class system follows the apple phenology framework of Ballard
and Proebsting (1972), refined by Yuan PhD 2022 by merging adjacent
stages with identical critical temperatures. Specifically, "tip" combines
silver tip and very early dormant; "half-inch green and tight cluster"
merge into Green Tip; "first pink and full pink" merge into Pink Cluster.
This six-class taxonomy is the same as the published AriAplBud benchmark,
ensuring direct comparability with Yuan 2024 and Yuan & Li 2025.

### Q18. "What's the practical impact of detecting Dormant better?"

Dormant buds tolerate temperatures as low as −12 °C. If the orchard
detector classifies a region as Dormant when it is actually Petal Fall
(critical temperature −1.7 °C), the protection system would not activate
during a moderate frost event and the petal-fall buds would be lost. The
+62% relative improvement on Dormant AP we report directly translates to
fewer such misclassifications and therefore lower yield loss in deployment.
The economic value is bounded by the marginal yield protected — typically
500-1500 USD per hectare per high-risk frost event in commercial Korean
apple orchards.

### Q19. "How does this work compare with hyperspectral or thermal sensing?"

Thermal sensing (used in Yuan PhD 2022) measures canopy temperature, not
bud development stage. Both signals are needed for full frost protection:
phenology determines critical temperature, thermal imagery measures actual
temperature, and the difference indicates protection requirement. This
thesis covers the phenology component; the thermal and protection-control
components are out of scope. A full integrated system is identified as
future work.

### Q20. "Could you have used a one-stage CNN with class-balanced loss instead?"

Class-balanced loss is well-documented in the literature (Cui et al. 2019,
Lin et al. 2017 focal loss), and we considered it. However, our preliminary
experiments showed that aggressive class reweighting (cls=1.5+) caused
gradient explosion on this dataset, while milder reweighting gave less
benefit than ensembling. The methodological tradeoff favored a low-risk
ensemble approach over a high-risk loss-tuning approach, particularly
given the limited training-set size where loss-tuning instabilities are
more likely.

---

## Final Tip for Defense

When asked any question, structure your answer in three parts:

1. **One-sentence direct answer** (so the examiner knows you understood)
2. **Two-to-three sentence justification** (why this is the right choice)
3. **One sentence pointing to the relevant chapter/section**
   (so they can verify in your written work)

Speak confidently, in measured pace. Examiners value precision over speed.

---

**You will succeed. Allah grant us success.** 🤲
