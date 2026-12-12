"""One-off repair: join the English half of two Kanchi Short descriptions onto its Tamil half with a literal \\n escape."""
import ast
import os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "w1_shorts.py")
raw = open(p, "rb").read().decode("utf-8")
lines = raw.replace("\r\n", "\n").split("\n")
out, i, joined = [], 0, 0
BS_N = chr(92) + "n"          # a backslash followed by n (the two characters)
while i < len(lines):
    if i + 1 < len(lines) and lines[i + 1].startswith(("The Perumal you worship", "In Kanchipuram")):
        out.append(lines[i] + BS_N + lines[i + 1])
        i += 2
        joined += 1
        continue
    out.append(lines[i])
    i += 1
txt = "\n".join(out)
ast.parse(txt)                  # raises if still broken, before anything is written
with open(p, "w", encoding="utf-8", newline="\n") as f:
    f.write(txt)
print("joined", joined, "- syntax ok, file written")
