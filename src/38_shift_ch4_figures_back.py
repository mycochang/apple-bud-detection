"""
After combining 5 separate prediction figures (4-9..4-13) into 1 composite
(4-9), the subsequent figures need to shift DOWN by 4:
  4-14 -> 4-10
  4-15 -> 4-11
  4-16 -> 4-12
  4-17 -> 4-13
  4-18 -> 4-14
  4-19 -> 4-15
  4-20 -> 4-16

Only renumber occurrences AFTER the qualitative section (4.5).
"""
import re
from pathlib import Path
PATH = (Path(__file__).resolve().parent.parent / "docs" / "thesis" / "chapter4_experiments_kr.md") if (Path(__file__).resolve().parent.parent / "docs" / "thesis" / "chapter4_experiments_kr.md").exists() else (Path(__file__).resolve().parent.parent / "thesis" / "chapter4_experiments_kr.md")

text = PATH.read_text(encoding="utf-8")

split_marker = "### 4.6 단일 모형 비교 요약"
idx = text.find(split_marker)
assert idx != -1, f"Cannot find {split_marker}"
before = text[:idx]
after = text[idx:]

# In `after`, shift [그림 4-N] for N=14..20 DOWN by 4 to N-4=10..16
# Process ascending so we don't double-renumber (small -> small is safe).
for old_n in range(14, 21):
    new_n = old_n - 4
    after = re.sub(rf"\[그림 4-{old_n}\]", f"[그림 4-{new_n}]", after)

new_text = before + after
PATH.write_text(new_text, encoding="utf-8")
print(f"Shifted figures in {PATH.name}")
print("  Section 4.5: [그림 4-9] (composite comparison)")
print("  Sections 4.6+: [그림 4-10..4-16] (was 4-14..4-20)")
