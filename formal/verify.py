#!/usr/bin/env python3
"""Check all named results, then perturb every independent signature."""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parent
STANDARD = {"propext", "Classical.choice", "Quot.sound"}
MODULES = "Divisors Cost Slack Prefix Paths Rotation Join Seven Spectrum Four Incidences Audit".split()
CHANGES = [
    ('spectrumBound', '3 ≤ G.degree', '2 ≤ G.degree'),
    ('spectrumBound', '5 ≤ i', '4 ≤ i'),
    ('spectrumBound', '1/4)', '1/3)'),
    ('spectrumBound', '∣ 1200000000000', '∣ 600000000000'),
    ('spectrumBound', '< 300000000000', '< 299999999999'),
    ('everyPrefix', '3 ≤ G.degree', '1 ≤ G.degree'),
    ('everyPrefix', '5 ≤ i', '3 ≤ i'),
    ('everyPrefix', '1/4)', '2/7)'),
    ('everyPrefix', '< 300000000000', '< 299999999999'),
    ('everyPrefix', '1200000000000 <', '1200000000001 <'),
    ('everyPrefix', '(1200000000000:ℚ)', '(1200000000001:ℚ)'),
    ('different', '3 ≤ G.degree', '2 ≤ G.degree'),
    ('different', '5 ≤ i', '4 ≤ i'),
    ('different', '4 ≤ #', '5 ≤ #'),
    ('twice', '3 ≤ G.degree', '2 ≤ G.degree'),
    ('twice', 'i < j', 'i = j'),
    ('retained', '2*L+t', '2*L+2*t'),
    ('retained', '≤ 2*h', '≤ 3*h'),
    ('retained', '3 ≤ 2*f', '2 ≤ 2*f'),
    ('retained', '= 2*t', '= 3*t'),
    ('retained', '10*(', '11*('),
    ('retained', '+8+t', '+9+t'),
    ('gap', '4 ∈ S', '5 ∈ S'),
    ('gap', '2501/', '2502/'),
    ('gap', 'i ≠ 4', 'i ≠ 5'),
    ('gap', '10000 ≤ i', '10001 ≤ i'),
    ('arithmetic', 'a < b', 'a ≤ b'),
    ('arithmetic', 'b-a+2', 'b-a+3'),
    ('arithmetic', 'c-a+2', 'c-a+1'),
    ('arithmetic', 'c-b+4', 'c-b+2'),
    ('arithmetic', 'a+c-b', 'a+c-b+1'),
    ('arithmetic', '301500000000', '301500000001')
]

def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def names():
    for mod in MODULES:
        text = (ROOT / (mod + ".lean")).read_text()
        require(not re.search(r"\b(?:sorry|admit|axiom|unsafe|native_decide|run_cmd|sorryAx)\b", text), mod)
        stack = []
        for s in text.splitlines():
            if s.startswith("namespace "):
                stack.append(s.split()[1])
            if s.startswith("end "):
                require(stack.pop() == s.split()[1], s)
            if s.startswith("theorem "):
                yield ".".join(stack + [s.split()[1]])
        require(not stack, mod)


def run(file, negative=False):
    args = ["lean", "-j1", "-s65536", "-DwarningAsError=true", "-Dformat.width=1000000"]
    if negative:
        args.append("--json")
    p = sp.run(args + [str(file.relative_to(ROOT))], cwd=ROOT, text=True, timeout=600,
               stdout=sp.PIPE, stderr=sp.STDOUT)
    (ROOT / "logs" / ("negative.txt" if negative else "axioms.txt")).write_text(p.stdout)
    if not negative:
        print(p.stdout, end="")
    require(p.returncode == int(negative), p.stdout[-1200:])
    return p.stdout


def check(directory):
    expected = list(names())
    require(len(set(expected)) == len(expected) == 51, "Incorrect declaration count")
    pos = directory / "Reports.lean"
    pos.write_text("import Audit\n" + "".join("#print axioms " + n + "\n" for n in expected))
    data = run(pos)
    rows = re.findall(r"'([^']+)' (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)", data)
    require([key for key, _ in rows] == expected, "Axiom reports missing or repeated")
    for key, values in rows:
        deps = {s.strip() for s in values.split(",") if s}
        require(deps <= STANDARD, (key, deps))
    print("All 51 axiom reports passed, including seven independent signatures.")

    text = (ROOT / "Audit.lean").read_text()
    out = text[:text.index("theorem spectrumBound")]
    changed = {}
    for i, (name, old, new) in enumerate(CHANGES):
        stmt = text.split("theorem " + name + " ", 1)[1].split("\n\n", 1)[0]
        decl, term = stmt.split(" :=\n")
        require(decl.count(old) == 1 and old != new and "\n" not in term, (name, old))
        out += f"theorem wrong{i} " + decl.replace(old, new) + " :=\n"
        changed[out.count("\n") + 1] = (name,old,new)
        out += term + "\n\n"
    out += "end Check\nend\nend Cycle65\n"
    neg = directory / "Perturbed.lean"
    neg.write_text(out)
    log = run(neg, negative=True)
    records = [json.loads(x) for x in log.splitlines() if x.strip()]
    require(len(records) == len(CHANGES) == len(changed) == 32 and
            Counter(m["pos"]["line"] for m in records) == Counter(changed.keys()) and
            all(m["severity"]=="error" and "type mismatch" in m["data"].lower() for m in records),
            [(m["pos"]["line"],changed.get(m["pos"]["line"]),m["data"][:120]) for m in records])
    for key, old, new in changed.values():
        print(f"Rejected {key} with {old!r} changed to {new!r}")
    print("All 32 altered targets rejected on their original proof lines.")


if __name__ == "__main__":
    (ROOT / "logs").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        check(Path(folder))
