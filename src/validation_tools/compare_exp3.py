"""Compare prompt-assisted owner-gating judgments with automated labels and deterministic RPC address results."""
import json
from pathlib import Path
import numpy as np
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


PKG = _PATHS["root"]
EV = _PATHS["evidence"] / "exp3"
OUT = _PATHS["out"]

gt  = pd.read_csv(OUT / "exp3_review_valid.csv")
enr = pd.read_csv(_PATHS["manifests"] / "exp3_prompt_assisted_manifest_enriched.csv")
rck = pd.read_csv(_PATHS["experiments"] / "exp3_independent_address_recheck_189.csv")

df = gt.merge(enr[["impl_id","proxy_address","impl","domain","function",
                   "proxy_type","etherscan_contract_name",
                   "canonical_function_signature","snapshot_block"]],
              on="impl_id", how="left")
df = df.merge(rck[["impl","operational_owner","upgrade_controller",
                   "resolution_status","address_verdict"]]
                .rename(columns={"address_verdict":"rpc_address_verdict"})
                .drop_duplicates("impl"),
              on="impl", how="left")
df.to_csv(OUT / "exp3_prompt_assisted_labels.csv", index=False)

def wilson(k,n,z=1.96):
    if n==0: return (np.nan,np.nan)
    p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return max(0,c-h), min(1,c+h)

print("="*66); print("PBS owner-gating  results"); print("="*66)
print(f" : {len(df)} ( )")
print("\ngating class:"); print(df["gating_class"].value_counts().to_string())

dec = df[df["gating_class"] != "INCONCLUSIVE"]
k = int((dec["gating_class"]=="CONFIRMED_OWNER_GATED").sum()); n = len(dec)
lo,hi = wilson(k,n)
print(f"\ndecidable: {n}/{len(df)}")
print(f"owner-gating positive agreement: {k}/{n} = {k/n*100:.1f}% [{lo*100:.1f}-{hi*100:.1f}%]")

wrong = int(df["gating_class"].isin(["WRONG_FUNCTION","WRONG_OVERRIDE"]).sum())
print(f"wrong function / wrong override: {wrong}")

cm = df["gating_class"].value_counts().to_frame("count")
cm.to_csv(OUT / "exp3_prompt_assisted_gate_confusion_matrix.csv")

print("\naddress verdicts (review):"); print(df["address_verdict"].value_counts().to_string())
if "rpc_address_verdict" in df.columns:
    agree = (df["address_verdict"] == df["rpc_address_verdict"]).sum()
    print(f"RPC  results : {agree}/{len(df)}")

print("\nproxy type address verdicts:")
ct = pd.crosstab(df["proxy_type"], df["address_verdict"])
print(ct.to_string())
ct.to_csv(OUT / "exp3_prompt_assisted_address_by_proxy_type.csv")

print("\ngating × address:")
print(pd.crosstab(df["gating_class"], df["address_verdict"]).to_string())

cmpok = df[df["address_verdict"].isin(["SAME_ADDRESS","DIFFERENT_ADDRESS"])]
if len(cmpok):
    ks = int((cmpok["address_verdict"]=="SAME_ADDRESS").sum())
    print(f"\n    : {ks}/{len(cmpok)} = {ks/len(cmpok)*100:.1f}%")
    print("  ※  sampled population  . population 189  results Usage.")

pd.DataFrame([{
    "measure":"owner-gating positive agreement (item-by-item review)",
    "n_sampled":len(df),"n_decidable":n,"n_confirmed":k,
    "agreement_pct":round(k/n*100,1),
    "wilson_ci":f"[{lo*100:.1f}-{hi*100:.1f}%]",
    "wrong_function_or_override":wrong,
    "custom_gate":int((df["gating_class"]=="CUSTOM_GATE").sum()),
    "other_role_gated":int((df["gating_class"]=="OTHER_ROLE_GATED").sum()),
    "inconclusive":int((df["gating_class"]=="INCONCLUSIVE").sum()),
}]).to_csv(OUT / "exp3_prompt_assisted_comparison_summary.csv", index=False)

(OUT / "exp3_prompt_assisted_review_README.md").write_text(f"""# exp3 — PBS owner-gating item-by-item review

## Method
 5  definition, modifier definition,  , RPC results  .
withhold pipeline labels and address_match.
  contract / modifier      verification.

## results
-  : {len(df)}
- decidable: {n}
- owner-gating positive agreement: {k}/{n} = {k/n*100:.1f}% [{lo*100:.1f}-{hi*100:.1f}%]
- wrong function / override: {wrong}

# Processing step.
{df["gating_class"].value_counts().to_string()}

# Processing step.
 address match 50 / mismatch 50  sampled
    population  .
""", encoding="utf-8")

print("\n:")
for f in sorted(OUT.glob("exp3_prompt_assisted_*")): print(f"  {f.name}")
