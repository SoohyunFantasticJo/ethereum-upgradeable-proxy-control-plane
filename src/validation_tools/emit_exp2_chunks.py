"""Generate five-record ABI-difference audit prompt chunks from frozen old/new ABI evidence."""
import json
from pathlib import Path

# --- path resolution (auto-patched) ---
import argparse as _ap, os as _os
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


EV = _PATHS["evidence"] / "exp2"
OUT = _PATHS["chunks"] / "exp2"
OUT.mkdir(parents=True, exist_ok=True)
CHUNK = 5


def canon(f):
    def ts(i):
        t = i.get("type", "")
        if t.startswith("tuple"):
            return f"({','.join(ts(c) for c in i.get('components', []))}){t[5:]}"
        return t
    return f"{f.get('name','')}({','.join(ts(i) for i in f.get('inputs', []))})"


def mutating(abi):
    out = set()
    for f in abi:
        if f.get("type") != "function":
            continue
        if f.get("stateMutability") in ("view", "pure"):
            continue
        if f.get("constant") is True:
            continue
        s = canon(f)
        if s and not s.startswith("("):
            out.add(s)
    return out


HEADER = r"""# ABI Difference Classification - Chunk {n} / {total}

Classify each of the following 5 records individually.

## Classification criteria

| Class | Condition |
|---|---|
| NO_CHANGE | removed = 0 and added = 0 |
| ADDITION_ONLY | removed = 0 and added >= 1 |
| FUNCTION_REMOVED | at least one function name disappears entirely and added = 0 |
| SIGNATURE_CHANGED | the function name remains but parameters change, no function name disappears, and added = 0 |
| MIXED_ADD_REMOVE | removals and additions are both present |
| INCONCLUSIVE | classification is not possible, for example because an ABI is unavailable |

**Precedence rule:** If both removals and additions are present, always assign MIXED_ADD_REMOVE.
Even when a function name disappears, do not assign FUNCTION_REMOVED if any addition is present.

## Output format

For each record, respond in exactly the following format.
**Copy n_removed and n_added exactly from the supplied data.**
They are used for integrity checks; a record is invalid if either value is copied incorrectly.

```
T0001 | MIXED_ADD_REMOVE | h | n_removed=11 | n_added=20 | 11 removals and 20 additions coexist
```

Field order: `transition_id | class | confidence(h/m/l) | n_removed=N | n_added=N | reason`

Output exactly 5 lines in this format and no additional explanation.

---

"""


def build():
    tids = sorted(p.name for p in EV.iterdir() if p.is_dir() and p.name.startswith("T"))
    chunks = [tids[i:i + CHUNK] for i in range(0, len(tids), CHUNK)]
    total = len(chunks)

    for ci, group in enumerate(chunks, 1):
        body = HEADER.format(n=ci, total=total, k=len(group))
        for tid in group:
            d = EV / tid
            meta = json.load(open(d / "meta.json"))
            try:
                ao = json.load(open(d / "old_abi.json"))
                an = json.load(open(d / "new_abi.json"))
            except Exception:
                body += f"\n## {tid}\n\nABI loading failed -> INCONCLUSIVE\n\n---\n"
                continue

            so, sn = mutating(ao), mutating(an)
            removed = sorted(so - sn)
            added = sorted(sn - so)
            on = {s.split("(")[0] for s in so}
            nn = {s.split("(")[0] for s in sn}
            rem_names = sorted(on - nn)
            add_names = sorted(nn - on)
            snc = []
            for x in sorted(on & nn):
                o = sorted(s for s in so if s.startswith(x + "("))
                w = sorted(s for s in sn if s.startswith(x + "("))
                if set(o) != set(w):
                    snc.append((x, o, w))

            body += f"\n## {tid}\n\n"
            body += f"- proxy: `{meta['proxy_address']}` ({meta.get('proxy_type')})\n"
            body += f"- old impl: `{meta['impl_old']}` — {len(so)} non-view function signatures\n"
            body += f"- new impl: `{meta['impl_new']}` — {len(sn)} non-view function signatures\n\n"
            body += f"**n_removed = {len(removed)}**, **n_added = {len(added)}**\n\n"

            body += f"### removed signatures ({len(removed)})\n\n```\n"
            body += ("\n".join(removed[:40]) if removed else "(none)") + "\n```\n"
            if len(removed) > 40:
                body += f"\n... and {len(removed)-40} more\n"

            body += f"\n### added signatures ({len(added)})\n\n```\n"
            body += ("\n".join(added[:40]) if added else "(none)") + "\n```\n"
            if len(added) > 40:
                body += f"\n... and {len(added)-40} more\n"

            body += f"\n### function names removed entirely ({len(rem_names)})\n\n```\n"
            body += (", ".join(rem_names[:30]) if rem_names else "(none)") + "\n```\n"

            body += f"\n### newly introduced function names ({len(add_names)})\n\n```\n"
            body += (", ".join(add_names[:30]) if add_names else "(none)") + "\n```\n"

            body += f"\n### retained names with signature changes ({len(snc)})\n\n```\n"
            if snc:
                for nm, o, w in snc[:10]:
                    body += f"{nm}\n  old: {o}\n  new: {w}\n"
            else:
                body += "(none)\n"
            body += "```\n\n---\n"

        (OUT / f"chunk_{ci:02d}.md").write_text(body, encoding="utf-8")

    print(f"Generated {total} prompt chunks -> {OUT}")
    return total


if __name__ == "__main__":
    build()
