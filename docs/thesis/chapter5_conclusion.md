# Chapter 5 — Conclusion and Future Work

---

## §5.1  Summary of What Was Built and What Was Learned

This thesis began with a concrete agricultural problem — frost
protection in apple orchards depends on knowing, in real time and
across whole hectares, which buds are at which phenological stage —
and ended with a complete, working framework that answers that
question from drone imagery on a single consumer-grade laptop.
Between the question and the answer sit four contributions, each of
which is worth restating with the lessons learned attached.

The first contribution is the YOLO11s-P2-768-stack architecture
itself. The decision to combine a small-variant backbone with a
stride-four detection head and a high-resolution input was not the
default choice; it is in fact the *only* choice that fits the six-
gigabyte hardware ceiling without batch-size instability. The lesson
underneath this choice is that hardware constraints, treated honestly,
sometimes point toward the strongest architecture rather than away
from it. The stride-four head matters most for objects whose pixel
diameter falls under the standard stride-eight receptive field — which
on this dataset means the rarest and most economically critical
phenological stages. The per-class results bear this out: the
proposed architecture delivers its largest gains on exactly the
classes where the standard architecture fails most often.

The second contribution is the imbalance-aware training stack.
A weighted classification loss combined with label smoothing and a
cosine learning-rate schedule lifts rare-class average precision
in a way that is both measurable and stable across random seeds.
The lesson here is that the three components are jointly required —
not optional and not redundant. Removing any one of them destabilizes
training at the small batch size that the six-gigabyte memory budget
demands. We verified this in preliminary experiments and report the
final recipe as a unit.

The third contribution is the paradigm-diverse inference ensemble.
Weighted Box Fusion across the proposed CNN detector and a transformer
reference (RT-DETR-l), followed by multi-scale test-time augmentation,
delivers the final test mean average precision of 0.7229. An equally
important finding from this part of the work is what does *not* work.
An ensemble of three CNN-family detectors of similar parameter scale
regressed below the strongest single-seed model. The lesson — that
ensemble members must contribute *independent* error patterns rather
than additional copies of correlated mistakes — is now empirically
documented in this thesis and may save other researchers a training
run or two.

The fourth contribution is the documented negative result on SAHI
sliced inference. Two configurations were tested (640-pixel tiles and
1280-pixel tiles) and both regressed overall mean average precision
despite lifting the rarest class. The failure mode was traced to
tile-boundary fragmentation of large flower clusters that exceed the
tile dimension. Rather than hide this experiment, we report it because
the corrective path — class-conditional slicing, applied only to the
small-object classes — is a legitimate piece of future work that
follows directly from understanding the failure.

The final headline result is mean average precision of 0.7229 at
intersection-over-union 0.5 on the held-out test split, validated
across three random seeds with standard deviation 0.0077. The
strongest single seed (seed 1) reaches 0.7124 alone, and the full
ensemble plus multi-scale test-time augmentation adds another 1.05
percentage points. Per-class average precision on the two rarest
phenological stages — Dormant and Silver Tip — climbs by 13.74 and
10.37 absolute percentage points respectively from the YOLO11s
baseline. The full pipeline runs end-to-end in approximately 30
GPU-hours on a single 6 GB consumer laptop GPU.

---

## §5.2  Practical Implications

Three practical implications follow from the work, and each one
points outward from the thesis toward something a reader or
practitioner can act on.

**Hardware accessibility for graduate research.** Every result in
this thesis was produced on a single laptop. The complete pipeline
runs without any cloud resource, without any data-center GPU, and
without any infrastructure beyond what a graduate student can fit
into a carry-on bag. This matters because object detection research
has been drifting steadily toward hardware barriers that exclude
smaller research groups. The work here is a demonstration that the
trade-off between hardware budget and result quality is not as
steep as the literature sometimes implies, and that careful
architectural choices can substitute, in part, for raw compute.

**The P2 stride-four head as a lever for rare-class agricultural
detection.** Across our experiments, the single most consistent
finding is that adding a stride-four prediction layer lifts
precisely the classes that the standard architecture handles worst.
For practitioners designing detectors for aerial agricultural
imagery — orchard buds, individual fruit, leaf-level pests, weed
species at seedling stage — the empirical evidence here suggests
that a P2 head is worth the parameter cost. It is not free (about
1.2 million additional parameters and a higher activation memory
footprint at training time), but the cost is bounded and the gain
on rare classes is the gain that matters most for downstream
intervention decisions.

**Direct relevance to Korean apple orchard frost protection.**
The phenology stages produced by this detector translate directly
into temperature thresholds for spring frost intervention. Dormant
buds tolerate roughly negative twelve degrees Celsius; petal-fall
buds are damaged below negative one point seven. A frost-protection
system that does not know which stage is dominant in which corner
of the orchard will either over-heat the whole field or fail to
heat the most vulnerable corner. The per-class gains reported here
— particularly the 13.74-percentage-point lift on Dormant detection
— translate into reduced misclassification at exactly the temperature
boundaries where misclassification is most expensive. At commercial
scale, the protected-yield value per high-risk frost event is on the
order of five hundred to fifteen hundred US dollars per hectare in
Korean apple orchards. Closing the rare-class accuracy gap is the
component of the detector that captures this value.

---

## §5.3  Limitations Honestly Acknowledged

No piece of research is complete without an honest accounting of
what it does *not* accomplish. Three limitations bound the present
work and frame the future directions that follow.

The dataset comes from a single orchard during a single growing
season. The AriAplBud collection used here was photographed at one
research orchard with two apple cultivars over the 2020 season.
Generalization to other orchards, other cultivars, other growing
regions, or other camera-and-flight configurations is not
demonstrated. A model that performs well on Pennsylvania research-
plot footage will not automatically perform well on Korean
commercial orchard footage, and direct deployment should anticipate
domain shift. This is a limitation of the available data, not of
the architecture, and the architecture itself is small enough that
fine-tuning on a few hundred labeled target-orchard images is
within reach of any agricultural extension office.

The split between training, validation, and test sets is stratified
random rather than temporally blocked. Sequential UAV frames within
a single flight pass can produce near-duplicate views of the same
canopy region, and a fully honest evaluation would reserve entire
flight dates for testing rather than randomly mixing dates across
splits. The validation-versus-test gap reported in §4.2 (between
2.5 and 5.3 percentage points across the three single models) is
consistent with the literature on stratified random splits and is
direction-correct (the model does worse on truly unseen data, as
it should). However, the precise magnitude of the test mean
average precision should be interpreted as an upper-bound estimate
of true field performance, not a tight one.

Finally, this thesis develops the *sensing* component of a frost-
protection system; it does not develop the *actuation* component.
The downstream stages — temperature-deficit calculation, heater
dispatch, irrigation scheduling, and monitoring of the closed loop —
are out of scope. The output of the detector is a spatially-tagged
phenology map; the consumer of that map is left to a future system.

---

## §5.4  Future Work

Five lines of future work follow directly from the contributions
and limitations above. They are ordered roughly by what we would
do first if given another year.

**Class-conditional SAHI inference.** The SAHI failure mode
documented in §4.6 is recoverable. The standard SAHI applies sliced
inference to every image regardless of object scale, and this is
what causes the regression on Bloom and Pink Cluster. A class-
conditional variant — apply sliced inference only on candidate
regions classified by the non-sliced detector as Dormant or Silver
Tip — preserves the rare-class boost without the large-class cost.
This is exactly the strategy recommended by the SAHI authors in
their original publication, and implementing it on top of the
current pipeline is a one-week engineering task.

**Temporal-block hold-out evaluation.** The dataset folder already
contains a temporally-isolated hold-out set (`holdout_092520/`) that
was not used in the present evaluation. Reporting a second headline
number on this hold-out — a number that is genuinely free of
sequential-frame leakage between training and test — would tighten
the generalization claim of the thesis and is straightforward to
execute. We anticipate the temporal-block number will sit two to
four percentage points below the stratified-random number reported
here, and the honest reporting of both is more informative than
either alone.

**Cross-orchard domain adaptation.** The trained detector is small
(10.6 million parameters) and amenable to fine-tuning on a few
hundred labeled target-domain images. Three concrete adaptation
strategies merit testing: (i) supervised fine-tuning on a small
Korean orchard set, (ii) unsupervised domain adaptation using
adversarial alignment between source and target feature
distributions, and (iii) self-supervised pretraining on the much
larger pool of unlabeled Korean orchard imagery before final
supervised fine-tuning. The detector is light enough that each of
these can be tested in a single afternoon on the same laptop
hardware.

**Edge deployment.** Single-model FP32 inference reaches
twenty-seven frames per second at the training resolution on the
laptop GPU. ONNX export with TensorRT FP16 compilation pushes this
to thirty-one point five frames per second at a peak memory
footprint under one gigabyte — well within the budget of Jetson Orin
NX (eight gigabytes) and Jetson Xavier NX (eight gigabytes). The
remaining engineering work is the deployment integration: a flight
controller that triggers inference on captured frames, a network
or onboard storage pipeline for the resulting phenology maps, and
a downstream visualization or actuation layer. None of these
are research questions; they are systems-engineering tasks.

**Multi-temporal phenology trajectories.** The detector as it
stands produces a phenology label for each detection in a single
frame at a single timestamp. The natural next step is to track
each canopy region across the season and produce per-tree
phenology *trajectories*: when did this tree enter green tip, when
did it reach bloom, when did petal fall begin. Trajectories
support finer-grained intervention decisions (which trees to
prune first, which to spray first, which to protect first during
frost events) and feed naturally into year-over-year orchard
management dashboards.

---

## §5.5  Closing

The detector described in this thesis is a small, careful, honest
piece of engineering. It does not solve agriculture, it does not
solve object detection, and it does not solve the broader problem
of consumer-hardware deep learning. What it does is take a real
agricultural problem — knowing which apple flower buds are at
which phenological stage, in real time, across an orchard — and
deliver a working, reproducible, transparently-evaluated system
that addresses that problem within practical hardware constraints.

The complete reproduction is version-controlled and distributed
alongside this document. Future research that builds on this work
is welcome to use, extend, criticize, or replace any component
of the pipeline. The trained weights, the scripts, the figures,
and the writing in this thesis are all artifacts of one graduate
student's two-year attempt to build something useful for one
specific agricultural application. We hope the result is useful
for that application, and we hope the methodology is useful
beyond it.

— END OF CHAPTER 5 —
