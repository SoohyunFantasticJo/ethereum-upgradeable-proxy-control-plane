"""Parse and summarize the prompt-assisted pipeline-negative audit for missed owner- or role-gating cases."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

OUT  = Path("outputs/cose")
EV   = Path("validation_evidence/a1fp")
RESP = Path("review_responses/a1fp")
V3   = Path("outputs/experiments_v3")
OUT.mkdir(parents=True, exist_ok=True)

CLASSES = {"OWNER_GATED", "ROLE_GATED", "MSGSENDER_SPECIFIC", "SELF_SERVICE",
           "PUBLIC_UNGATED", "INTERNAL", "NOT_IN_SOURCE", "INCONCLUSIVE"}

LINE_RE = re.compile(
    r"^\s*(F\d{3})\s*\|\s*(\w+)\s*\|\s*([hml])\s*\|\s*"
    r"contract\s*=\s*([^|]+?)\s*\|\s*evidence\s*=\s*([^|]+?)\s*\|\s*(.+?)\s*$",
    re.M)


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def ci(k, n):
    lo, hi = wilson(k, n)
    return f"[{lo*100:.1f}–{hi*100:.1f}%]" if n else ""


# ── collect judgments ────────────────────────────────────────────
rows = []
if not RESP.exists():
    raise SystemExit(f"{RESP} ")
for f in sorted(RESP.glob("*.txt")):
    text = f.read_text(encoding="utf-8")
    for fid, cls, conf, contract, evid, reason in LINE_RE.findall(text):
        rows.append({
            "fp_id": fid, "review_class": cls.strip().upper(),
            "confidence": conf, "claimed_contract": contract.strip(),
            "evidence": evid.strip(), "reason": reason.strip(),
        })
rev = pd.DataFrame(rows).drop_duplicates("fp_id", keep="last")
print(f" : {len(rev)}")

bad = rev[~rev["review_class"].isin(CLASSES)]
if len(bad):
    print(f"[] definition  {len(bad)}: {bad['review_class'].unique()}")

# Processing step.
def src_text(fid):
    p = EV / fid / "source.json"
    if not p.exists():
        return ""
    try:
        raw = json.loads(p.read_text()).get("SourceCode", "") or ""
    except Exception:
        return ""
    s = raw.strip()
    if s.startswith("{{") and s.endswith("}}"):
        s = s[1:-1]
    if s.startswith("{"):
        try:
            j = json.loads(s)
            if "sources" in j:
                return "\n".join(v.get("content", "") for v in j["sources"].values())
            parts = [v["content"] for v in j.values()
                     if isinstance(v, dict) and "content" in v]
            if parts:
                return "\n".join(parts)
        except Exception:
            pass
    return raw

checks = []
for r in rev.itertuples():
    s = src_text(r.fp_id)
    probs = []
    if not s:
        probs.append("SOURCE_MISSING")
    else:
        c = r.claimed_contract
        if c and not re.search(
                rf"\b(contract|library|interface)\s+{re.escape(c)}\b", s):
            probs.append("CONTRACT_NOT_IN_SOURCE")
    if r.review_class not in CLASSES:
        probs.append("INVALID_CLASS")
    checks.append({"fp_id": r.fp_id,
                   "integrity_status": "OK" if not probs else ";".join(probs)})
chk = pd.DataFrame(checks)
rev = rev.merge(chk, on="fp_id", how="left")
chk.to_csv(OUT / "a1fp_integrity_report.csv", index=False)

n_ok = int((rev["integrity_status"] == "OK").sum())
print(f" : OK {n_ok}/{len(rev)}")
if n_ok < len(rev):
    print(rev[rev["integrity_status"] != "OK"][
        ["fp_id", "claimed_contract", "integrity_status"]].to_string(index=False))

# ── merge manifest ────────────────────────────────────────
man = pd.read_csv(OUT / "a1fp_sample_manifest.csv")
df = rev.merge(man, on="fp_id", how="left")
df.to_csv(OUT / "a1fp_review_records.csv", index=False)

# Processing step.
print("\n" + "=" * 70)
print("  x  ")
print("=" * 70)
cm = pd.crosstab(df["gating_kind"], df["review_class"])
print(cm.to_string())
cm.to_csv(OUT / "a1fp_confusion_matrix.csv")

# Processing step.
print("\n" + "=" * 70)
print("missed owner-gating detections (false negative)")
print("=" * 70)
rows2 = []
for kind in ["MSGSENDER_CHECK", "PUBLIC_UNGATED"]:
    sub = df[df["gating_kind"] == kind]
    n = len(sub)
    k = int((sub["review_class"] == "OWNER_GATED").sum())
    kr = int((sub["review_class"] == "ROLE_GATED").sum())
    print(f"{kind}: {n}  owner gating {k} ({k/n*100:.1f}%) {ci(k, n)}, "
          f"role gating {kr}")
    rows2.append({
        "pipeline_class": kind, "n_sampled": n,
        "review_owner_gated": k, "review_role_gated": kr,
        "owner_miss_rate": round(k / n, 4),
        "owner_miss_ci": ci(k, n),
        "privileged_miss_rate": round((k + kr) / n, 4),
        "privileged_miss_ci": ci(k + kr, n),
    })

tot_n = len(df)
tot_k = int((df["review_class"] == "OWNER_GATED").sum())
tot_kr = int((df["review_class"] == "ROLE_GATED").sum())
rows2.append({
    "pipeline_class": "TOTAL", "n_sampled": tot_n,
    "review_owner_gated": tot_k, "review_role_gated": tot_kr,
    "owner_miss_rate": round(tot_k / tot_n, 4),
    "owner_miss_ci": ci(tot_k, tot_n),
    "privileged_miss_rate": round((tot_k + tot_kr) / tot_n, 4),
    "privileged_miss_ci": ci(tot_k + tot_kr, tot_n),
})
miss = pd.DataFrame(rows2)
miss.to_csv(OUT / "a1fp_owner_detection_miss.csv", index=False)

print(f"\noverall: {tot_n}  owner {tot_k}, role {tot_kr}")
print(f" gating  : {tot_k+tot_kr}/{tot_n} = "
      f"{(tot_k+tot_kr)/tot_n*100:.1f}% {ci(tot_k+tot_kr, tot_n)}")

# Processing step.
print("\n" + "=" * 70)
print("    (  )")
print("=" * 70)
NON_PRIV = ["SELF_SERVICE", "PUBLIC_UNGATED"]
n_np = int(df["review_class"].isin(NON_PRIV).sum())
print(f"self-service  public: {n_np}/{tot_n} = {n_np/tot_n*100:.1f}% {ci(n_np, tot_n)}")

dom = pd.crosstab(df["domain"], df["review_class"])
dom["total"] = dom.sum(axis=1)
dom = dom.sort_values("total", ascending=False)
print("\n:")
print(dom.to_string())
dom.to_csv(OUT / "a1fp_by_domain.csv")

dr = []
for d, g in df.groupby("domain"):
    n = len(g)
    npv = int(g["review_class"].isin(NON_PRIV).sum())
    ow = int((g["review_class"] == "OWNER_GATED").sum())
    dr.append({
        "domain": d, "n_sampled": n,
        "non_privileged": npv,
        "non_privileged_rate": round(npv / n, 4),
        "non_privileged_ci": ci(npv, n),
        "owner_gated_missed": ow,
    })
drdf = pd.DataFrame(dr).sort_values("n_sampled", ascending=False)
print("\n   :")
print(drdf.to_string(index=False))
drdf.to_csv(OUT / "a1fp_domain_nonprivileged.csv", index=False)

# Processing step.
print("\n" + "=" * 70)
print("owner gating  ")
print("=" * 70)
ow = df[df["review_class"] == "OWNER_GATED"]
for r in ow.itertuples():
    print(f"  {r.fp_id} [{r.gating_kind}] {r.domain}/{r.function}")
    print(f"      {r.evidence[:100]}")
ow.to_csv(OUT / "a1fp_missed_owner_cases.csv", index=False)

pat = []
for r in ow.itertuples():
    e = r.evidence
    if re.search(r"modifier\s+only\w*Or\w*", e) or "||" in e:
        p = "OR-combined modifier (owner OR other)"
    elif re.search(r"_(check|require)Only\w*Owner", e):
        p = "body helper call (_checkOnlyOwner etc.)"
    elif "_checkRolesOrOwner" in e:
        p = "role-or-owner helper"
    else:
        p = "other"
    pat.append({"fp_id": r.fp_id, "pattern": p, "evidence": e[:120]})
pdf = pd.DataFrame(pat)
print("\n :")
print(pdf["pattern"].value_counts().to_string())
pdf.to_csv(OUT / "a1fp_miss_patterns.csv", index=False)

# Processing step.
pd.DataFrame([{
    "measure": "PBS gating classification validity (negative-class sample)",
    "n_sampled": tot_n,
    "sample_definition": "MSGSENDER_CHECK 50 + PUBLIC_UNGATED 50, domain-proportional, seed=42",
    "integrity_ok": n_ok,
    "owner_gated_missed": tot_k,
    "owner_miss_rate": round(tot_k / tot_n, 4),
    "owner_miss_ci": ci(tot_k, tot_n),
    "role_gated_missed": tot_kr,
    "privileged_missed_total": tot_k + tot_kr,
    "privileged_miss_rate": round((tot_k + tot_kr) / tot_n, 4),
    "non_privileged_confirmed": n_np,
    "non_privileged_rate": round(n_np / tot_n, 4),
    "note": "AI-assisted item-by-item source inspection; not human manual review",
}]).to_csv(OUT / "a1fp_summary.csv", index=False)

print("\n" + "=" * 70)
for f in sorted(OUT.glob("a1fp_*.csv")):
    print(f"  {f.name}")
