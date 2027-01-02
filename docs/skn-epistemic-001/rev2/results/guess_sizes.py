"""How far was each guess from the answer? Read from report.txt.   python3 guess_sizes.py
Written after the results were open. A description, not planned and without a verdict."""
import re
import statistics
from pathlib import Path

N = r"([+-][\d.]+)"
rows = re.findall(rf"^(Q\d (?:FIRST|TEAM)) .*? {N} \[{N}, {N}\] .*?\| Claude {N} .*?\| ChatGPT {N} .*?\| Gemini {N} ", Path(__file__).with_name("report.txt").read_text(), re.M)
assert len(rows) == 14
for k, who in enumerate(("Claude", "ChatGPT", "Gemini")):
    far = [abs(float(r[4 + k]) - float(r[1])) for r in rows]
    inside = sum(float(r[2]) <= float(r[4 + k]) <= float(r[3]) for r in rows)
    print(f"{who:8} mean distance {statistics.fmean(far):.4f}, median {statistics.median(far):.4f}, inside the interval {inside} of 14")
