"""
Resequence all citations to strict first-appearance order across chapters.

Old numbers are scattered (e.g., [17], [18], [19] appear in Chapter 1 §1).
After this script: Chapter 1 starts with [1], [2], [3], ... in document order.

Method: scan each chapter in order, build a map of old→new based on first
appearance, then apply with placeholder pass to avoid collision.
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

# Match [N] OR [N, N] OR [N, N, N] inline citations
CITATION_GROUP_RX = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")
SINGLE_RX = re.compile(r"\d+")

# Special map: old [29] (Carion DETR ext) was duplicate of [12] (Carion DETR);
# merge them by mapping both to the same new number.
DUPLICATE_MERGE = {"29": "12"}


def build_remap():
    """Build {old_str → new_int} based on first appearance across chapters."""
    remap = {}
    next_num = 1
    for fname in CHAPTERS:
        text = (THESIS / fname).read_text(encoding="utf-8")
        for m in CITATION_GROUP_RX.finditer(text):
            for old in SINGLE_RX.findall(m.group(1)):
                # Resolve duplicate merge
                canonical = DUPLICATE_MERGE.get(old, old)
                if canonical not in remap:
                    remap[canonical] = next_num
                    next_num += 1
                if old != canonical:
                    remap[old] = remap[canonical]  # alias to same new num
    return remap


def apply_remap(text, remap):
    """Two-pass: old → @PLACEHOLDER@ → new. Avoids collision."""
    # Pass 1: convert each [N, M, ...] to [@N@, @M@, ...]
    def to_placeholder(m):
        nums = SINGLE_RX.findall(m.group(1))
        return "[" + ", ".join(f"@{n}@" for n in nums) + "]"
    intermediate = CITATION_GROUP_RX.sub(to_placeholder, text)

    # Pass 2: convert each @N@ to actual new number
    def from_placeholder(m):
        old = m.group(1)
        new = remap.get(old, None)
        if new is None:
            return f"[?{old}?]"
        return str(new)
    final = re.sub(r"@(\d+)@", from_placeholder, intermediate)
    return final


def main():
    print("Building remap...")
    remap = build_remap()
    # Print canonical entries only (skip aliases)
    seen_values = set()
    sorted_remap = []
    for old, new in remap.items():
        if new not in seen_values:
            seen_values.add(new)
            sorted_remap.append((new, old))
    sorted_remap.sort()
    print(f"\nFirst-appearance order ({len(sorted_remap)} unique references):")
    for new, old in sorted_remap:
        print(f"  old [{old}] -> new [{new}]")

    print("\nApplying remap to chapter files...")
    for fname in CHAPTERS:
        path = THESIS / fname
        text = path.read_text(encoding="utf-8")
        new_text = apply_remap(text, remap)
        path.write_text(new_text, encoding="utf-8")
        cites = sorted(set(int(c) for c in
                           SINGLE_RX.findall(
                               "".join(CITATION_GROUP_RX.findall(new_text))
                           )))
        print(f"  [OK] {fname}: {cites}")

    print("\nDone.")


if __name__ == "__main__":
    main()
