"""Shortens the extra Kanchi Short tags so each Short has 25 tags and <= 500 characters (YouTube's tag limit). Atomic write."""
import ast
import os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "w1_shorts.py")
t = open(p, encoding="utf-8").read()
old = ('extra = {"kanchi-riddle-short": ["stone chain kanchipuram", "100 pillar mandapam kanchipuram"],\n'
       '             "kanchi-umbrella-short": ["garuda vahanam", "kanchipuram vaikasi festival"]}')
new = ('extra = {"kanchi-riddle-short": ["kanchi", "perumal secret"],\n'
       '             "kanchi-umbrella-short": ["garuda"]}')
assert t.count(old) == 1, t.count(old)
t = t.replace(old, new)
ast.parse(t)
with open(p + ".new", "w", encoding="utf-8", newline="\n") as fh:
    fh.write(t)
os.replace(p + ".new", p)
print("extra tags shortened")
