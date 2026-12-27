"""Short controls for the replay, including mutations of actual records."""
import io
import runpy
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O or -OO")
check = runpy.run_path(str(Path(__file__).with_name("check.py")))


def row(P, a, recipe):
    return check["row"](P, a, iter(recipe.split()), Counter())


def reject(f, *args):
    try:
        f(*args)
    except AssertionError:
        return
    raise RuntimeError(f"false acceptance of {args}")


bridge = (8, 12)
rotate = (12, 18, 20, 28)
switch = (8, 12, 24)
empty = (12, 18, 20, 27)
twice = (12, 18, 22, 40, 58, 66)
assert row(bridge, 29, "2 12 B 12") == (3, 2)
assert row(rotate, 55, "2 20 R 28") == (3, 3)
assert row(switch, 417, "2 12 S 24 B 12") == (3, 2)
assert row(empty, 42, "2 20 S 20 S 12 S 18 X") == (3, 3)
# The second stage must see 40 afresh. No price can be refunded.
assert row(twice, 120, "3 12 S 40 B 22 4 58 S 18 S 58 S 40 E 22") == (5, 5)
reject(row, bridge, 29, "2 12 E 12")        # endpoint alone insufficient
reject(row, rotate, 55, "2 20 E 28")        # need a rotation exclusion
reject(row, bridge, 22, "2 12 B 12")        # equality in the gap condition
reject(row, switch, 35, "2 12 S 24 B 12")   # L+K-1 must be strictly below a
reject(row, empty, 42, "2 20 S 20 S 12 X")  # residual selected length 18
reject(row, bridge, 29, "2 12 S 8 E 12")       # a short ear survives
reject(row, bridge, 29, "2 8 E 8")          # missing gap before 12
reject(row, (7, 8), 29, "3 7 E 8")        # remaining girth not above 8

# Subdivision of K_8 once, with its actual spectrum and t=2.
# The resulting graph has v=36, e=56 and fails (4).
for name in ("endpoint", "rotation", "bridge"):
    assert not check["density"]((6, 8, 10, 12, 14, 16), 2, name)
# A separate nontrivial final-chord control, h=2.
assert not check["density"](tuple(range(12, 229, 4)), 2, "rotation")

# A counterfeit one-node tree per girth is structurally complete but
# has the wrong score stream. It must not pass graph-only replay either.
fake = [s for g in range(7, 68) for s in (f"g {g}\n", "0\n")]
with redirect_stdout(io.StringIO()):
    reject(check["replay"], iter(fake))
    reject(check["replay"], iter(fake + ["0\n"]))
    reject(check["replay"], iter(["g 8\n"]))
print("PASS positive records, deletion mutations, graph controls and fake traces")
