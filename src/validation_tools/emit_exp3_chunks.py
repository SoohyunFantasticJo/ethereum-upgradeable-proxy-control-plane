"""Generate five-record owner-gating audit prompt chunks from frozen source and RPC evidence."""
import json
import re
from pathlib import Path

import pandas as pd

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


EV = _PATHS["evidence"] / "exp3"
RCK = _PATHS["experiments"] / "exp3_independent_address_recheck_189.csv"
OUT = _PATHS["chunks"] / "exp3"
OUT.mkdir(parents=True, exist_ok=True)
CHUNK = 5

recheck = pd.read_csv(RCK) if RCK.exists() else None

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
            d = json.loads(s)
            if "sources" in d and isinstance(d["sources"], dict):
                return {k: v.get("content", "") for k, v in d["sources"].items()}
            out = {k: v["content"] for k, v in d.items()
                   if isinstance(v, dict) and "content" in v}
            if out:
                return out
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
                {"body": content[start:i + 1], "parents": plist,
                 "file": fname, "kind": kind})
    return out


def find_func_defs(body, fname):
    res = []
    for m in re.finditer(rf"function\s+{re.escape(fname)}\s*\(", body):
        brace = body.find("{", m.end())
        semi = body.find(";", m.end())
        if semi != -1 and (brace == -1 or semi < brace):
            res.append((body[m.start():semi + 1], None))
            continue
        if brace == -1:
            continue
        sig = body[m.start():brace]
        depth, i = 0, brace
        while i < len(body) and i < brace + 3000:
            if body[i] == "{":
                depth += 1
            elif body[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        res.append((sig, body[brace:i + 1]))
    return res


def find_named_block(all_bodies, kind, name, maxlen=1500):
    pat = re.compile(rf"{kind}\s+{re.escape(name)}\s*(\([^)]*\))?[^{{;]*\{{")
    for content in all_bodies:
        m = pat.search(content)
        if not m:
            continue
        brace = content.rfind("{", m.start(), m.end())
        depth, i = 0, brace
        while i < len(content) and i < brace + maxlen:
            if content[i] == "{":
                depth += 1
            elif content[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        return re.sub(r"\s+", " ", content[brace:i + 1])
    return None


def clean(t, n=400):
    return re.sub(r"\s+", " ", t)[:n] if t else ""


HEADER = r"""# PBS Owner-Gating Classification - Chunk {n} / {total}

Classify each of the following 5 records individually.

## Decision 1: gating class

| Class | Condition |
|---|---|
| CONFIRMED_OWNER_GATED | the modifier or delegated check ultimately resolves to owner() or an _owner/owner state-variable comparison |
| OTHER_ROLE_GATED | role-based authorization such as onlyRole or hasRole |
| CUSTOM_GATE | a condition that is neither owner-based nor role-based, such as an admin-slot comparison or balance check |
| PUBLIC_OR_SELF_SERVICE | no gate is present, or the function is internal/private or self-service |
| WRONG_FUNCTION | the target function is absent from the source |
| WRONG_OVERRIDE | a base implementation rather than the final override was selected |
| INCONCLUSIVE | the modifier definition or other required evidence cannot be found |

**Important**
- If a function has multiple modifiers, inspect all of them. If any modifier resolves to an owner comparison, assign CONFIRMED_OWNER_GATED.
- Do not classify from a name such as `_checkOwner` alone; follow the delegated body.
- A direct state-variable comparison such as `require(msg.sender == owner)` is owner gating.
- An interface declaration without an implementation body is not an implementation.

## Decision 2: address agreement

| Class | Condition |
|---|---|
| SAME_ADDRESS | operational owner == upgrade controller |
| DIFFERENT_ADDRESS | the two addresses differ |
| UPGRADE_CONTROLLER_UNRESOLVED | the upgrade controller is unresolved |
| OPERATIONAL_OWNER_UNRESOLVED | the operational owner is unresolved |
| NOT_OWNER_AUTHORIZED_UUPS | the record is UUPS but `_authorizeUpgrade` is not onlyOwner-authorized |
| INCONCLUSIVE | the address verdict cannot be determined |

Compare the two addresses in the supplied RPC results.

## Output format

For each record, respond in exactly the following format.
**Copy the contract and modifier names exactly from the supplied data.**
They are used for integrity checks; a record is invalid if either field is copied incorrectly.

```
I003 | CONFIRMED_OWNER_GATED | SAME_ADDRESS | h | contract=OssifiableProxy | modifier=onlyOwner | onlyOwner delegates to _checkOwner, which compares owner()
```

Field order:
`impl_id | gating_class | address_verdict | confidence(h/m/l) | contract=X | modifier=Y | reason`

Use `modifier=none` when no modifier is present. Join multiple modifiers with commas.
Output exactly 5 lines in this format and no additional explanation.

---

"""


def build():
    iids = sorted(p.name for p in EV.iterdir() if p.is_dir() and p.name.startswith("I"))
    chunks = [iids[i:i + CHUNK] for i in range(0, len(iids), CHUNK)]
    total = len(chunks)

    for ci, group in enumerate(chunks, 1):
        body = HEADER.format(n=ci, total=total, k=len(group))
        for iid in group:
            d = EV / iid
            meta = json.load(open(d / "meta.json"))
            body += f"\n## {iid}\n\n"
            body += f"- proxy: `{meta['proxy_address']}` ({meta.get('proxy_type')})\n"
            body += f"- impl: `{meta['impl']}`\n"
            body += f"- domain: {meta['domain']} / **target function: `{meta['function']}`**\n"
            body += f"- etherscan contract name: `{meta.get('etherscan_contract_name')}`\n"
            body += f"- canonical signature: `{meta.get('canonical_function_signature')}`\n"
            body += f"- snapshot block: {meta.get('snapshot_block')}\n\n"

            try:
                sj = json.load(open(d / "source.json"))
                raw = sj.get("SourceCode", "") or ""
            except Exception:
                body += "Source loading failed -> INCONCLUSIVE\n\n---\n"
                continue

            units = split_units(raw)
            all_bodies = [c for c in units.values() if c]
            contracts = parse_contracts(units)
            fname = meta["function"]

            holders = []
            for cname, entries in contracts.items():
                for e in entries:
                    defs = find_func_defs(e["body"], fname)
                    if defs:
                        holders.append((cname, e, defs))

            all_parents = set()
            for entries in contracts.values():
                for e in entries:
                    all_parents.update(e["parents"])

            body += f"### contracts defining `{fname}` ({len(holders)})\n\n"
            if not holders:
                body += "```\n(definition not found)\n```\n"
            for cname, e, defs in holders[:5]:
                is_leaf = cname not in all_parents
                body += f"**{cname}** ({e['kind']}, `{e['file']}`)"
                body += "  ← LEAF (candidate final override)\n\n" if is_leaf else "\n\n"
                body += f"- inherits: `{e['parents'][:6]}`\n\n"
                for sig, fbody in defs:
                    body += "```solidity\n" + clean(sig, 250) + "\n```\n"
                    if fbody is None:
                        body += "\n(declaration only — not an implementation)\n\n"
                        continue
                    mods = re.findall(r"\b(only[A-Za-z_]\w*|[a-z_]\w*Only)\b", sig)
                    body += f"\n- applied modifiers: `{mods if mods else ['none']}`\n\n"
                    body += "body:\n```solidity\n" + clean(fbody, 300) + "\n```\n\n"
                    for mod in mods:
                        mb = find_named_block(all_bodies, "modifier", mod)
                        if mb:
                            body += f"**modifier `{mod}` definition:**\n```solidity\n{clean(mb, 250)}\n```\n\n"
                            for helper in re.findall(r"\b(_[a-zA-Z]\w*)\s*\(", mb):
                                hb = find_named_block(all_bodies, "function", helper)
                                if hb:
                                    body += f"→ `{helper}()`:\n```solidity\n{clean(hb, 220)}\n```\n\n"
                        else:
                            body += f"**modifier `{mod}` definition: not found in supplied source**\n\n"

            if len(holders) > 5:
                body += f"\n... and {len(holders)-5} more defining contracts\n\n"

            body += "### RPC query results\n\n```\n"
            if recheck is not None:
                rr = recheck[recheck["impl"] == meta["impl"]]
                if len(rr):
                    r0 = rr.iloc[0]
                    body += f"operational owner:   {r0['operational_owner']}\n"
                    body += f"upgrade controller:  {r0['upgrade_controller']}\n"
                    body += f"resolution path:     {r0['resolution_path']}\n"
                    body += f"resolution status:   {r0['resolution_status']}\n"
                    if pd.notna(r0.get("uups_authorize_check")):
                        body += f"UUPS _authorizeUpgrade: {r0['uups_authorize_check']}\n"
                else:
                    body += "(no matching record in the 189-record RPC recheck)\n"
            else:
                body += "(RPC recheck file unavailable)\n"
            body += "```\n\n---\n"

        (OUT / f"chunk_{ci:02d}.md").write_text(body, encoding="utf-8")

    print(f"Generated {total} prompt chunks -> {OUT}")
    return total


if __name__ == "__main__":
    build()
