"""
Renumber Chapter 4 figures: the new 4.5 qualitative section added [그림 4-9]
to [그림 4-13], but the existing later sections also had [그림 4-9] to
[그림 4-15]. Shift the existing ones up by 5 to: [그림 4-14] to [그림 4-20].

Only renumber occurrences AFTER the new 4.5 section in the file.
"""
import re
from pathlib import Path
PATH = (Path(__file__).resolve().parent.parent / "docs" / "thesis" / "chapter4_experiments_kr.md") if (Path(__file__).resolve().parent.parent / "docs" / "thesis" / "chapter4_experiments_kr.md").exists() else (Path(__file__).resolve().parent.parent / "thesis" / "chapter4_experiments_kr.md")

text = PATH.read_text(encoding="utf-8")

# Find the start of the OLD §4.6 (now renamed; previously was §4.5 비교 요약).
# The new 4.5 section content goes from "### 4.5 정성적 검출 결과 시각화" up to
# (but not including) "### 4.6 단일 모형 비교 요약". After that "4.6", the
# existing figures with numbers 4-9 to 4-15 need to be shifted up by 5.

split_marker = "### 4.6 단일 모형 비교 요약"
idx = text.find(split_marker)
assert idx != -1, f"Cannot find {split_marker}"
before = text[:idx]
after = text[idx:]

# In `after`, shift [그림 4-N] for N=9..15 to N+5=14..20
# (Process descending so we don't double-renumber)
for old_n in range(15, 8, -1):
    new_n = old_n + 5
    after = re.sub(rf"\[그림 4-{old_n}\]", f"[그림 4-{new_n}]", after)

new_text = before + after
PATH.write_text(new_text, encoding="utf-8")
print(f"Renumbered Chapter 4 figures in {PATH.name}")
print("New figure numbering:")
print("  4.5 정성적 검출 결과 시각화: [그림 4-9] to [그림 4-13]")
print("  Existing later figures: shifted from [4-9..4-15] to [4-14..4-20]")
