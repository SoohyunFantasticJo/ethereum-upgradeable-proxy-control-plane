"""Display frozen source evidence for a selected implementation, function, modifier, or search term."""
import argparse, json, re
from pathlib import Path

# --- path resolution (auto-patched) ---
import argparse as _ap
from pathlib import Path as _P

def _resolve_paths():
    p = _ap.ArgumentParser(add_help=False)
    p.add_argument("--package-root", default=None)
    p.add_argument("--input-dir", default=None)
    p.add_argument("--output-dir", default=None)
    a, _ = p.parse_known_args()
    # Normalize caller-supplied paths before resolving artifact-relative locations.
    root = (
        _P(a.package_root).resolve()
        if a.package_root
        else _P(__file__).resolve().parent.parent.parent
    )
    evidence = (
        _P(a.input_dir).resolve()
        if a.input_dir
        else root.parent / "validation_evidence"
    )
    output = (
        _P(a.output_dir).resolve()
        if a.output_dir
        else root / "validation"
    )
    return {
        "root": root,
        "evidence": evidence,
        "responses": root / "scripts" / "review_responses",
        "out": output,
        "chunks": root / "scripts" / "review_chunks",
        "experiments": root / "experiments",
        "manifests": root / "manifests",
        "validation": root / "validation",
        "tables": root / "tables",
    }

_PATHS = _resolve_paths()
# --- end auto-patch ---


EV = _PATHS["evidence"] / "exp3"

def units_of(iid):
    raw = json.load(open(EV/iid/"source.json")).get("SourceCode","") or ""
    s = raw.strip()
    if s.startswith("{{") and s.endswith("}}"): s = s[1:-1]
    if s.startswith("{"):
        try:
            d = json.loads(s)
            if "sources" in d: return {k:v.get("content","") for k,v in d["sources"].items()}
            o = {k:v["content"] for k,v in d.items() if isinstance(v,dict) and "content" in v}
            if o: return o
        except Exception: pass
    return {"<single-file>": raw}

def block(content, start):
    brace = content.find("{", start)
    if brace == -1: return content[start:start+400]
    depth, i = 0, brace
    while i < len(content) and i < brace+4000:
        if content[i]=="{": depth+=1
        elif content[i]=="}":
            depth-=1
            if depth==0: break
        i+=1
    return content[start:i+1]

ap = argparse.ArgumentParser()
ap.add_argument("impl_id")
ap.add_argument("--function"); ap.add_argument("--modifier")
ap.add_argument("--grep"); ap.add_argument("--files", action="store_true")
ap.add_argument("--context", type=int, default=2)
a = ap.parse_args()

u = units_of(a.impl_id)

if a.files:
    for f, c in u.items(): print(f"{len(c):>8}  {f}")
elif a.function:
    for f, c in u.items():
        for m in re.finditer(rf"function\s+{re.escape(a.function)}\s*\(", c):
            print(f"\n=== {f} ===")
            print(block(c, m.start()))
elif a.modifier:
    for f, c in u.items():
        for m in re.finditer(rf"modifier\s+{re.escape(a.modifier)}\b", c):
            print(f"\n=== {f} ===")
            print(block(c, m.start()))
elif a.grep:
    for f, c in u.items():
        lines = c.split("\n")
        for i, ln in enumerate(lines):
            if re.search(a.grep, ln):
                lo = max(0, i-a.context); hi = min(len(lines), i+a.context+1)
                print(f"\n=== {f}:{i+1} ===")
                for j in range(lo, hi):
                    print(f"{'>' if j==i else ' '} {lines[j]}")
else:
    m = json.load(open(EV/a.impl_id/"meta.json"))
    print(json.dumps(m, indent=2, ensure_ascii=False))
