"""Draw the stratified pipeline-negative audit sample, freeze source evidence, and generate review prompts."""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V3    = Path("outputs/experiments_v3")
SRC   = Path("data/raw/etherscan")
ABI   = Path("data/raw/etherscan_abi")
OUT   = Path("outputs/cose")
EV    = Path("validation_evidence/a1fp")
CH    = Path("review_chunks/a1fp")
for d in (OUT, EV, CH):
    d.mkdir(parents=True, exist_ok=True)

RNG = np.random.default_rng(42)
TARGETS = {"MSGSENDER_CHECK": 50, "PUBLIC_UNGATED": 50}
CHUNK = 5


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


# ── sample extraction ────────────────────────────────────────────
fn = pd.read_csv(V3 / "exp3v3_function_level.csv")
print(f"overall records {len(fn):,}")

rows = []
for kind, n_target in TARGETS.items():
    pool = fn[fn["gating_kind"] == kind].copy()
    print(f"\n{kind}: population {len(pool)}")
    print(pool["domain"].value_counts().to_string())

    # domain-proportional stratification
    take = []
    props = pool["domain"].value_counts(normalize=True)
    for dom, p in props.items():
        k = max(1, int(round(n_target * p)))
        sub = pool[pool["domain"] == dom]
        k = min(k, len(sub))
        take.append(sub.sample(k, random_state=42))
    got = pd.concat(take)
    # fill the target sample size
    if len(got) > n_target:
        got = got.sample(n_target, random_state=42)
    elif len(got) < n_target:
        rest = pool[~pool.index.isin(got.index)]
        need = min(n_target - len(got), len(rest))
        if need > 0:
            got = pd.concat([got, rest.sample(need, random_state=42)])
    got["sample_group"] = kind
    rows.append(got)
    print(f"  sampled {len(got)}")

samp = pd.concat(rows).reset_index(drop=True)
samp["fp_id"] = [f"F{i:03d}" for i in range(1, len(samp) + 1)]
print(f"\ntotal sample: {len(samp)} records; unique implementations: {samp['impl'].nunique()}")

WANT = ["fp_id", "sample_group", "proxy_address", "impl", "domain",
        "function", "gating_kind", "role_name", "addr_status",
        "stored_controller", "controller_type"]
manifest = samp[[c for c in WANT if c in samp.columns]]
manifest.to_csv(OUT / "a1fp_sample_manifest.csv", index=False)
print(f"manifest: {OUT / 'a1fp_sample_manifest.csv'}")


# ── freeze evidence ────────────────────────────────────────
def load_src(impl):
    p = SRC / f"{str(impl).lower()}_source.json"
    return p.read_bytes() if p.exists() else None


def load_abi(impl):
    p = ABI / f"{str(impl).lower()}_abi.json"
    return p.read_bytes() if p.exists() else None


print("\n=== freeze evidence ===")
idx = []
for r in samp.itertuples():
    d = EV / r.fp_id
    d.mkdir(exist_ok=True)
    meta = {
        "fp_id": r.fp_id, "sample_group": r.sample_group,
        "proxy_address": r.proxy_address, "impl": r.impl,
        "domain": r.domain, "function": r.function,
        "pipeline_gating_kind_WITHHELD": True,
    }
    sb = load_src(r.impl)
    if sb:
        (d / "source.json").write_bytes(sb)
        meta["source_sha256"] = sha256_bytes(sb)
        try:
            meta["contract_name"] = json.loads(sb).get("ContractName", "")
        except Exception:
            pass
    else:
        meta["source"] = "unavailable"
    ab = load_abi(r.impl)
    if ab:
        (d / "abi.json").write_bytes(ab)
        meta["abi_sha256"] = sha256_bytes(ab)
    (d / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    idx.append(meta)

ix = pd.DataFrame(idx)
ix.to_csv(EV / "index.csv", index=False)
print(f" {len(ix)},   {ix.get('source_sha256', pd.Series()).notna().sum()}")


# Processing step.
CONTRACT_RE = re.compile(
    r"\b(?:abstract\s+)?(contract|library|interface)\s+([A-Za-z_]\w*)"
    r"(?:\s+is\s+([^{]+))?\s*\{", re.M)


def split_units(raw):
    if not raw:
        return {}
    s = raw.strip()
    if s.startswith("{{") and s.endswith("}}"):
        s = s[1:-1]
    if s.startswith("{"):
        try:
            j = json.loads(s)
            if "sources" in j and isinstance(j["sources"], dict):
                return {k: v.get("content", "") for k, v in j["sources"].items()}
            o = {k: v["content"] for k, v in j.items()
                 if isinstance(v, dict) and "content" in v}
            if o:
                return o
        except Exception:
            pass
    return {"<single-file>": raw}


def parse_contracts(units):
    out = {}
    for fname, content in units.items():
        if not content:
            continue
        for m in CONTRACT_RE.finditer(content):
            kind, name, parents = m.group(1), m.group(2), m.group(3)
            start = content.find("{", m.start())
            depth, i = 0, start
            while i < len(content):
                if content[i] == "{":
                    depth += 1
                elif content[i] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            plist = []
            if parents:
                for p in re.split(r",", parents):
                    pn = re.match(r"\s*([A-Za-z_]\w*)", p)
                    if pn:
                        plist.append(pn.group(1))
            out.setdefault(name, []).append(
                {"body": content[start:i+1], "parents": plist,
                 "file": fname, "kind": kind})
    return out


def find_func(body, fname):
    res = []
    for m in re.finditer(rf"function\s+{re.escape(fname)}\s*\(", body):
        brace = body.find("{", m.end())
        semi = body.find(";", m.end())
        if semi != -1 and (brace == -1 or semi < brace):
            res.append((body[m.start():semi+1], None))
            continue
        if brace == -1:
            continue
        sig = body[m.start():brace]
        depth, i = 0, brace
        while i < len(body) and i < brace + 4000:
            if body[i] == "{":
                depth += 1
            elif body[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        res.append((sig, body[brace:i+1]))
    return res


def find_block(bodies, kind, name, maxlen=1500):
    pat = re.compile(rf"{kind}\s+{re.escape(name)}\s*(\([^)]*\))?[^{{;]*\{{")
    for c in bodies:
        m = pat.search(c)
        if not m:
            continue
        brace = c.rfind("{", m.start(), m.end())
        depth, i = 0, brace
        while i < len(c) and i < brace + maxlen:
            if c[i] == "{":
                depth += 1
            elif c[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        return re.sub(r"\s+", " ", c[brace:i+1])
    return None


def clean(t, n=400):
    return re.sub(r"\s+", " ", t)[:n] if t else ""


HEADER = r"""# PBS False-Negative Audit - Chunk {n} / {total}

Classify each of the following 5 records individually.

These functions were classified by the automated pipeline as **not owner-gated**.
The objective is to identify records that were actually owner-gated but missed by the pipeline.
The automated classification is withheld.

## Classification criteria

| Class | Condition |
|---|---|
| OWNER_GATED | the modifier or function body ultimately resolves to owner(), _owner, or an owner state-variable comparison |
| ROLE_GATED | role-based authorization such as onlyRole or hasRole |
| MSGSENDER_SPECIFIC | msg.sender is compared with a specific non-owner address or mapping |
| SELF_SERVICE | the caller acts only on the caller's own assets or position, for example burning the caller's own tokens |
| PUBLIC_UNGATED | no caller access-control check is present |
| INTERNAL | the function is internal or private |
| NOT_IN_SOURCE | the target function cannot be found in the source |
| INCONCLUSIVE | the available evidence is insufficient |

**Important**
- `require(msg.sender == owner)` is OWNER_GATED.
- `require(msg.sender == someOtherAddress)` is MSGSENDER_SPECIFIC.
- `_burn(msg.sender, amount)` is SELF_SERVICE when it affects only the caller's assets.
- Inspect all modifiers when several are attached.
- Follow helper definitions such as `_checkOwner()`.

## Output format

```
F001 | OWNER_GATED | h | contract=MyToken | evidence=require(msg.sender == owner) | direct comparison with the owner state variable
```

Fields: `fp_id | class | confidence(h/m/l) | contract=X | evidence=key code | reason`

Copy the `contract=` name exactly from the supplied data.
Output exactly 5 lines in this format and no additional explanation.

---

"""

print("\n=== Generate prompt chunks ===")
ids = list(samp["fp_id"])
chunks = [ids[i:i+CHUNK] for i in range(0, len(ids), CHUNK)]
smap = samp.set_index("fp_id")

for ci, group in enumerate(chunks, 1):
    body = HEADER.format(n=ci, total=len(chunks), k=len(group))
    for fid in group:
        r = smap.loc[fid]
        d = EV / fid
        body += f"\n## {fid}\n\n"
        body += f"- proxy: `{r['proxy_address']}`\n"
        body += f"- impl: `{r['impl']}`\n"
        body += f"- domain: {r['domain']} / **target function: `{r['function']}`**\n"

        sp = d / "source.json"
        if not sp.exists():
            body += "\nSource unavailable -> INCONCLUSIVE\n\n---\n"
            continue
        try:
            raw = json.loads(sp.read_text()).get("SourceCode", "") or ""
        except Exception:
            body += "\nSource parsing failed -> INCONCLUSIVE\n\n---\n"
            continue

        units = split_units(raw)
        bodies = [c for c in units.values() if c]
        contracts = parse_contracts(units)
        fname = r["function"]

        holders = []
        for cname, entries in contracts.items():
            for e in entries:
                defs = find_func(e["body"], fname)
                if defs:
                    holders.append((cname, e, defs))
        all_parents = set()
        for entries in contracts.values():
            for e in entries:
                all_parents.update(e["parents"])

        body += f"\n### definitions of `{fname}` ({len(holders)} contracts)\n\n"
        if not holders:
            body += "```\n(definition not found)\n```\n"
        for cname, e, defs in holders[:4]:
            leaf = cname not in all_parents
            body += f"**{cname}** ({e['kind']}, `{e['file']}`)"
            body += "  ← LEAF (candidate final override)\n\n" if leaf else "\n\n"
            for sig, fb in defs:
                body += "```solidity\n" + clean(sig, 250) + "\n```\n"
                if fb is None:
                    body += "\n(declaration only; no implementation body)\n\n"
                    continue
                mods = re.findall(r"\b(only[A-Za-z_]\w*|[a-z_]\w*Only)\b", sig)
                body += f"\nmodifier: `{mods}`\n\n"
                body += "body:\n```solidity\n" + clean(fb, 500) + "\n```\n\n"
                for mod in mods:
                    mb = find_block(bodies, "modifier", mod)
                    if mb:
                        body += f"**modifier `{mod}`:**\n```solidity\n{clean(mb, 250)}\n```\n\n"
                        for h in re.findall(r"\b(_?[a-zA-Z]\w*)\s*\(", mb):
                            if h in ("require", "revert", "if"):
                                continue
                            hb = find_block(bodies, "function", h)
                            if hb:
                                body += f"→ `{h}()`:\n```solidity\n{clean(hb, 200)}\n```\n\n"
                                break
                    else:
                        body += f"**modifier `{mod}` definition: not found in supplied source**\n\n"
                # Processing step.
                reqs = re.findall(r"(require\s*\([^;]{0,160};|revert\s+\w+[^;]{0,80};)", fb or "")
                if reqs:
                    body += "Body-level checks:\n```solidity\n"
                    for q in reqs[:4]:
                        body += clean(q, 160) + "\n"
                    body += "```\n\n"
        body += "\n---\n"
    (CH / f"chunk_{ci:02d}.md").write_text(body, encoding="utf-8")

print(f"Generated {len(chunks)} prompt chunks -> {CH}")
print("\nNext: review the chunks, save the responses, and run the collection script.")
