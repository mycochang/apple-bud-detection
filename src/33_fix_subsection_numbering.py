"""
Fix subsection numbering in Korean chapter files to use X.Y format.

For each chapter file:
  - "## 제 N 절 ..." defines section N (current_section_num)
  - "### 1. ..." → "### N.1 ..."  (renumber based on enclosing section)
  - "### 2. ..." → "### N.2 ..."
  - etc.
"""
import re
from pathlib import Path
ROOT = (Path(__file__).resolve().parent.parent / "docs" / "thesis") if (Path(__file__).resolve().parent.parent / "docs" / "thesis").exists() else (Path(__file__).resolve().parent.parent / "thesis")
FILES = [
    "chapter2_related_research_kr.md",
    "chapter3_methodology_kr.md",
    "chapter4_experiments_kr.md",
]

SECTION_RX = re.compile(r"^## 제 (\d+) 절\s+(.*)$")
SUBSECTION_RX = re.compile(r"^### (\d+)\.\s+(.+)$")

for fname in FILES:
    path = ROOT / fname
    if not path.exists():
        print(f"[skip] {fname}")
        continue
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    out = []
    current_section = 0
    for ln in lines:
        m = SECTION_RX.match(ln)
        if m:
            current_section = int(m.group(1))
            out.append(ln)
            continue
        m = SUBSECTION_RX.match(ln)
        if m and current_section > 0:
            sub_num = int(m.group(1))
            title = m.group(2)
            # Convert to "X.Y" format
            out.append(f"### {current_section}.{sub_num} {title}")
            continue
        out.append(ln)
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"[OK] renumbered {fname}")

print("\nDone. All chapter files use X.Y subsection numbering matching TOC.")
