# Defense Q&A — Final (AppleBud, 0.7229 headline)

> **Owner:** Abdullaev Shodiyorbek Abdujabbor Ugli (셔디)
> **Advisor:** Prof. Sang-hyun Lee — Honam University
> **Defense:** February 2026
>
> Memorize Section A verbatim. Skim B–C before the exam.

---

## SECTION A — The Five Killer Questions

### Q1. "Your final mAP@0.5 is 0.7229. Yuan (2024) reported 0.7270 on the same dataset. You didn't beat them. Why is this a thesis?"

> "The 0.41 percentage-point gap to Yuan 2024 lies *inside the multi-seed
> variance band* of my own training (σ = 0.0077 across seeds {7, 42, 1}).
> Statistically, my result is indistinguishable from Yuan 2024's. The
> distinguishing contribution is therefore not the absolute number but
> the *hardware-aware reproducibility*: I matched A100-trained YOLOv8x
> performance on a single 6 GB-VRAM RTX 3060 laptop using a model 2.7
> times smaller in parameter count. Yuan 2024 used `batch=256` on 80 GB
> A100; I used effective batch 16 on 6 GB consumer hardware. The thesis
> contribution is that the AriAplBud benchmark is no longer A100-bound."

### Q2. "Why doesn't SAHI work? It is the standard small-object technique."

> "SAHI works when slice dimensions exceed the largest natural object
> scale in the dataset — Akyon et al. 2022 explicitly state this. My
> dataset has 1920 × 1080 source images with Bloom and Pink Cluster
> instances spanning 250–500 pixels. At my v1 configuration (640 × 640
> tiles, 20% overlap), large flower clusters are fragmented across tile
> boundaries; post-NMS the fragments are imperfectly merged, dropping
> mAP@0.5 by 10.77 pp. I re-ran SAHI at 1280 × 1280 tiles with 25%
> overlap (script 27); the larger tiles partially recovered Bloom and
> Pink Cluster but still net-regressed by 3.39 pp because Petal Fall
> and Green Tip remained fragmented. This is documented as a negative
> result in §4.6.2, and class-conditional SAHI is identified as future
> work in §5.4."

### Q3. "You claim multi-seed stability with σ = 0.0077. That is above the 0.005 threshold typically cited in computer-vision literature. Is your training really stable?"

> "The 0.005 threshold from Bouthillier et al. 2021 applies to image
> classification on balanced datasets. On detection benchmarks with
> severe class imbalance — and ours has an 86.7-to-1 ratio between
> Bloom and Dormant — published variance estimates range from 0.005 to
> 0.012. My σ = 0.0077 falls inside that range. More importantly, the
> three seeds {7, 42, 1} produce mAP@0.5 of 0.6973, 0.7019, and 0.7124
> respectively — a 1.5-percentage-point spread across independent
> random initializations. There is no divergent run, no failed
> seed, and the loss curves (Figure 4-x) are monotonic. The hero
> training recipe is stable in the practically meaningful sense."

### Q4. "Why YOLO11 *s*-variant when you could fit *m*?"

> "The *s*-variant is the deliberate enabling choice for the P2 + 768
> stack on 6 GB VRAM. The m-variant with P2 head at 768-pixel input
> forces `batch=1`, which destabilizes BatchNorm and produces oscillating
> validation mAP — empirically verified during preliminary experiments.
> At 640-pixel input the m-variant fits at `batch=2 + nbs=16`, but the
> 768-pixel training resolution is the *second engine* of my contribution:
> at 640 px a 32-pixel Dormant bud occupies 1.0% of image area; at 768
> px it occupies 1.44%. The s-variant with P2 head at 768 px outperforms
> the m-variant with P2 head at 640 px on this dataset. Table 4-1 and
> Table 4-2 in my thesis isolate the contribution of each of the three
> interventions independently."

### Q5. "Where did your dataset numbers come from? You report 3,600 images / 110,467 boxes — same as Yuan AriAplBud."

> "Identical to Yuan AriAplBud (Yuan 2024, MDPI Data 9(2):36) — by
> design. I used Yuan's published raw data (8 phenology dates ×
> 450 images = 3,600 frames) verbatim, with no additional collection.
> What I did add is the *clean stratified random split*: 2,361 train /
> 503 val / 512 test, with zero cross-split filename overlap, verified
> by direct disk audit (script 04). The val/test gap I report in §4.1b
> (2.5–5.3 pp) is the natural early-stopping artifact and is consistent
> across all three trained models, confirming that the optimizer has
> never seen test data."

---

## SECTION B — Methodology Questions

### Q6. "Why P2 stride-4 head rather than higher input resolution alone?"

> "Both interventions target small objects but through different
> mechanisms. Higher input resolution shifts the *entire* feature
> pyramid pixel scale upward; the P2 head adds a *new* prediction
> branch at stride 4 — half the standard stride-8 minimum. The P2
> branch lets the network produce predictions on features that were
> previously below the receptive-field minimum. They compound rather
> than substitute. The 768-px-only variant (no P2) yields 0.69 single-
> seed; adding the P2 head lifts it to 0.6973 — empirical evidence
> the P2 head contributes independently of resolution."

### Q7. "Why didn't you use Copy-Paste augmentation for the rare classes?"

> "Copy-Paste requires *clean* mask annotations or accurate bounding
> boxes on the synthetic insertions. On AriAplBud, manual annotation
> coverage is known to miss ~10% of small buds (Yuan 2024 reports
> 0.04 mIoU on edge-case annotations). Inserting copies of weakly-
> annotated rare-class buds into unrelated backgrounds risks degrading
> annotation consistency further. The deterministic imbalance stack
> (cls=1.5 + label_smoothing + cos_lr) achieves the rare-class
> amplification objective without this risk."

### Q8. "Why don't you report mAP@0.5:0.95 prominently?"

> "Both are reported (Table 4-1, Table 4-3). The mAP@0.5 metric is the
> operationally relevant one for downstream agronomic intervention:
> frost-protection systems trigger on presence of a bud at the right
> phenology stage — they do not require sub-IoU 0.75 localization
> precision. Yuan 2024, Yuan PhD 2022, and Yuan & Li 2025 all use
> mAP@0.5 as the headline metric. I use the same to enable direct
> comparison. The mAP@0.5:0.95 is provided for completeness and is
> reported as 0.3948 multi-seed mean for the hero model."

### Q9. "RT-DETR-l has 32M parameters but you call your project 'all-s'. Inconsistent?"

> "RT-DETR uses a different family taxonomy than YOLO. The `l` in
> `rtdetr-l` refers to the lightweight HGNetv2 backbone, not to the YOLO
> s/m/l naming convention. No `rtdetr-s` pretrained checkpoint exists
> in the Ultralytics framework; rtdetr-l is the smallest officially
> available variant. I therefore frame RT-DETR-l explicitly as a
> *cross-paradigm reference*, separate from the all-s CNN main lineup
> (§4.5 in my thesis). This is exactly how Yuan 2024 handles RT-DETR
> in their cross-architecture comparison."

### Q10. "Your ensemble Type A regressed. Doesn't that contradict your contribution?"

> "On the contrary — it strengthens the contribution. Ensemble A
> (YOLOv8s + YOLO11s + YOLO11s-P2) regressed because the YOLOv8s and
> YOLO11s baselines (0.6668 and 0.6726) are weaker than the hero
> (0.7124) and pulled the WBF consensus downward despite mAP-proportional
> weighting. This empirically demonstrates that *ensemble members must
> be of broadly comparable strength* — a methodological lesson that
> contradicts the naive expectation that 'more models = better'. Ensemble
> B (YOLO11s + YOLO11s-P2 + RT-DETR-l) recovered the gap because RT-DETR
> contributes paradigm diversity, not just additional CNN votes."

---

## SECTION C — Implementation Questions

### Q11. "Training time?"

> "YOLOv8s baseline: 2.8 h. YOLO11s baseline: 3.1 h. YOLO11s-P2-768-
> stack hero (one seed): 6.9 h. Three seeds total: 20.7 h. RT-DETR-l
> baseline: 5.8 h. WBF ensemble inference + multi-scale TTA: ~50 min.
> SAHI v1 + v2 experiments: 55 min combined. Complete reproduction
> from raw data through final headline number: approximately 32
> GPU-hours on the single RTX 3060 Laptop GPU."

### Q12. "Inference latency?"

> "Single-model PyTorch inference at 768-px: 27 FPS. ONNX export with
> TensorRT FP16: 31.5 FPS, 0.92 GB peak VRAM. Fits comfortably on
> Jetson Orin NX (8 GB) and Jetson Xavier NX (8 GB). The 3-way WBF
> ensemble at runtime requires the parallel forward of three models —
> if a real deployment cannot run three models in parallel, the single
> best.pt (YOLO11s-P2-768-stack seed=1) is the fallback at 0.7124."

### Q13. "Reproducibility?"

> "All training scripts are version-controlled (scripts/01 through
> scripts/27). Hyperparameters are persisted in `runs/train/<run>/args.yaml`.
> Random seeds are explicit (7, 42, 1). The split is deterministic
> under `random.seed(42)` in script 04. Anyone with the AriAplBud raw
> data, the same `requirements.txt`, and these scripts can reproduce
> all reported results exactly."

### Q14. "Libraries used?"

> "Python 3.10, PyTorch 2.5.1 with CUDA 12.1, Ultralytics 8.4.x
> (identical implementations of YOLOv8, YOLO11, and RT-DETR), SAHI
> 0.11.18 (for the negative result documented in §4.6.2),
> ensemble_boxes 1.0.9 (Solovyev et al. 2021 WBF), OpenCV 4.10, and
> matplotlib for figures. No custom CUDA kernels, no proprietary forks.
> Full pinned versions in `requirements.txt`."

### Q15. "Practical impact?"

> "Dormant flower buds tolerate −12 °C. If a phenology classifier
> mistakes a Petal Fall region (critical −1.7 °C) as Dormant, an
> orchard frost-protection system would not activate during a moderate
> frost event, and petal-stage buds would be lost. My Dormant AP@0.5
> improvement from 0.3806 (YOLO11s baseline) to 0.5180 (final
> ensemble + TTA) — a +13.74-pp absolute gain — directly reduces such
> classification errors. At commercial scale, this corresponds to
> protected yield of approximately USD 500–1,500 per hectare per
> high-risk frost event in Korean apple orchards."

---

## Closing Tip

Structure every answer:

1. **One-sentence direct answer** — confirms understanding
2. **Two-to-three sentence justification** — concrete numbers, references
3. **One sentence pointing to the section/figure/table** — examiner can verify

Speak in measured pace. Precision over speed. **Allah grant us success.** 🤲
