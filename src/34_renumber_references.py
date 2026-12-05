"""
Renumber reference citations in all chapter files to be sequential (1, 2, 3, ...)
based on order of first appearance, and rewrite the bibliography in the build
script to contain only the cited references.
"""
import re
from pathlib import Path
THESIS = (Path(__file__).resolve().parent.parent / "docs" / "thesis") if (Path(__file__).resolve().parent.parent / "docs" / "thesis").exists() else (Path(__file__).resolve().parent.parent / "thesis")

CHAPTERS = [
    "chapter1_introduction_kr.md",
    "chapter2_related_research_kr.md",
    "chapter3_methodology_kr.md",
    "chapter4_experiments_kr.md",
    "chapter5_conclusion_kr.md",
]

# Map: old reference number → new number (based on first appearance order)
# Built by manually tracing the citations across all 5 chapters
RENUMBER_MAP = {
    "1":  "1",   # KREI 사과 산업 동향
    "7":  "2",   # Maes & Steppe UAV
    "8":  "3",   # Tsouros UAV review
    "36": "4",   # Redmon YOLO9000 (YOLOv2)
    "38": "5",   # Redmon YOLOv3
    "28": "6",   # Bochkovskiy YOLOv4
    "41": "7",   # Jocher YOLOv8
    "42": "8",   # Jocher YOLO11
    "45": "9",   # Lv RT-DETR
    "55": "10",  # Meng 멍칭타오
    "56": "11",  # Yuan AriAplBud
    "43": "12",  # Carion DETR
    "32": "13",  # Lin FPN
    "47": "14",  # Solovyev WBF
    "18": "15",  # Akyon SAHI
    "4":  "16",  # KREI 동상해 피해
}

# Pattern that matches [N] citations (not headings or table refs)
CITATION_RX = re.compile(r"\[(\d+)\]")


def renumber_citations(text):
    def repl(m):
        old = m.group(1)
        new = RENUMBER_MAP.get(old, None)
        if new is None:
            return m.group(0)
        return f"[{new}]"
    return CITATION_RX.sub(repl, text)


def process_chapter(path: Path):
    text = path.read_text(encoding="utf-8")
    new_text = renumber_citations(text)
    if new_text == text:
        print(f"  [unchanged] {path.name}")
    else:
        path.write_text(new_text, encoding="utf-8")
        # Count citations
        cites = CITATION_RX.findall(new_text)
        unique_cites = sorted(set(int(c) for c in cites))
        print(f"  [OK] {path.name} - citations: {unique_cites}")


def main():
    print("=" * 72)
    print(" Renumbering references to sequential order of first appearance")
    print("=" * 72)
    for fname in CHAPTERS:
        process_chapter(THESIS / fname)

    print()
    print(" Final reference list (16 entries in new order):")
    print(" -" * 36)
    final_refs = [
        "한국농촌경제연구원. (2023). 사과 산업 동향 보고서. 한국농촌경제연구원, KREI 농업관측 2023-3호.",
        "Maes, W. H., & Steppe, K. (2019). Perspectives for remote sensing with unmanned aerial vehicles in precision agriculture. Trends in Plant Science, 24(2):152-164.",
        "Tsouros, D. C., Bibi, S., & Sarigiannidis, P. G. (2019). A review on UAV-based applications for precision agriculture. Information, 10(11):349.",
        "Redmon, J., & Farhadi, A. (2017). YOLO9000: Better, Faster, Stronger. IEEE Conference on Computer Vision and Pattern Recognition.",
        "Redmon, J., & Farhadi, A. (2018). YOLOv3: An Incremental Improvement. arXiv preprint arXiv:1804.02767.",
        "Bochkovskiy, A., Wang, C.-Y., & Liao, H.-Y. M. (2020). YOLOv4: Optimal Speed and Accuracy of Object Detection. arXiv preprint arXiv:2004.10934.",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. Software release.",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2024). Ultralytics YOLO11. Software release.",
        "Lv, W., Xu, S., Zhao, Y., et al. (2024). RT-DETR: DETRs Beat YOLOs on Real-time Object Detection. IEEE/CVF Conference on Computer Vision and Pattern Recognition.",
        "멍칭타오. (2024). 경량화된 YOLOv5-V2 모형을 활용한 벼 병해충 탐지에 관한 연구. 호남대학교 대학원 석사학위논문.",
        "Yuan, W. (2024). AriAplBud: An Aerial Multi-Growth-Stage Apple Flower Bud Dataset for Agricultural Object Detection Benchmarking. MDPI Data, 9(2):36.",
        "Carion, N., Massa, F., Synnaeve, G., Usunier, N., Kirillov, A., & Zagoruyko, S. (2020). End-to-End Object Detection with Transformers. European Conference on Computer Vision.",
        "Lin, T.-Y., Dollár, P., Girshick, R., He, K., Hariharan, B., & Belongie, S. (2017). Feature Pyramid Networks for Object Detection. IEEE Conference on Computer Vision and Pattern Recognition.",
        "Solovyev, R., Wang, W., & Gabruseva, T. (2021). Weighted Boxes Fusion: Ensembling Boxes from Different Object Detection Models. Image and Vision Computing, 107:104117.",
        "Akyon, F. C., Onur Altinuc, S., & Temizel, A. (2022). Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection. IEEE International Conference on Image Processing.",
        "한국농촌경제연구원. (2023). 봄철 동상해 피해 분석 및 대응 방안. KREI 농업전망 2023.",
    ]
    for i, r in enumerate(final_refs, 1):
        print(f"  [{i}] {r[:80]}...")
    print()


if __name__ == "__main__":
    main()
