"""Compare prompt-assisted ABI-difference judgments with deterministic transition classifications."""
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
OUT = _PATHS["out"]

gt  = pd.read_csv(OUT / "exp2_review_valid.csv")
man = pd.read_csv(PKG / "manifests" / "exp2_prompt_assisted_manifest.csv")
rev = pd.read_csv(_PATHS["experiments"] / "exp2_revised_transition_results.csv")

m = man.merge(rev[["impl_old","impl_new","change_type_fixed"]]
                .drop_duplicates(subset=["impl_old","impl_new"]),
              on=["impl_old","impl_new"], how="left")
df = gt.merge(m[["transition_id","proxy_address","impl_old","impl_new",
                 "pipeline_class","change_type_fixed"]],
              on="transition_id", how="left")

BREAK_GT   = {"FUNCTION_REMOVED","SIGNATURE_CHANGED","MIXED_ADD_REMOVE"}
BREAK_PIPE = {"FUNCTION_REMOVED","SIGNATURE_CHANGED"}
df["prompt_break"]   = df["prompt_class"].isin(BREAK_GT)
df["pipeline_break"] = df["change_type_fixed"].isin(BREAK_PIPE)
df["prompt_collapsed"] = df["prompt_class"].replace({"MIXED_ADD_REMOVE":"FUNCTION_REMOVED"})
df["multiclass_agree"] = df["prompt_collapsed"] == df["change_type_fixed"]
df["binary_agree"]     = df["prompt_break"] == df["pipeline_break"]
df.to_csv(OUT / "exp2_prompt_assisted_labels.csv", index=False)

def wilson(k,n,z=1.96):
    if n==0: return (np.nan,np.nan)
    p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return max(0,c-h), min(1,c+h)

def kappa(a,b):
    cats=sorted(set(a)|set(b)); n=len(a)
    obs=sum(1 for x,y in zip(a,b) if x==y)/n
    pa=pd.Series(a).value_counts(normalize=True)
    pb=pd.Series(b).value_counts(normalize=True)
    exp=sum(pa.get(c,0)*pb.get(c,0) for c in cats)
    return (obs-exp)/(1-exp) if exp<1 else np.nan

print("="*66); print("ABI   "); print("="*66)
print(f" : {len(df)} ( )")
print("\njudgment distribution:"); print(df["prompt_class"].value_counts().to_string())

cm = pd.crosstab(df["prompt_collapsed"], df["change_type_fixed"],
                 rownames=["review"], colnames=["pipeline"])
print("\nMulticlass :"); print(cm.to_string())
cm.to_csv(OUT / "exp2_prompt_assisted_confusion_matrix.csv")

k_m=int(df["multiclass_agree"].sum()); n_m=len(df)
lo_m,hi_m=wilson(k_m,n_m)
kp_m=kappa(df["prompt_collapsed"].tolist(), df["change_type_fixed"].tolist())
k_b=int(df["binary_agree"].sum()); n_b=len(df)
lo_b,hi_b=wilson(k_b,n_b)
kp_b=kappa(df["prompt_break"].astype(str).tolist(),
           df["pipeline_break"].astype(str).tolist())

print(f"\nmulticlass agreement: {k_m}/{n_m} = {k_m/n_m*100:.1f}% [{lo_m*100:.1f}-{hi_m*100:.1f}%] kappa {kp_m:.3f}")
print(f"binary agreement:     {k_b}/{n_b} = {k_b/n_b*100:.1f}% [{lo_b*100:.1f}-{hi_b*100:.1f}%] kappa {kp_b:.3f}")

rows=[]
for pc in ["FUNCTION_REMOVED","SIGNATURE_CHANGED","NO_CHANGE","ADDITION_ONLY"]:
    sub=df[df["change_type_fixed"]==pc]
    if len(sub)==0: continue
    k=int(sub["multiclass_agree"].sum()); n=len(sub)
    lo,hi=wilson(k,n)
    print(f"  {pc:20s}: {k}/{n} = {k/n*100:.1f}% [{lo*100:.1f}-{hi*100:.1f}%]")
    rows.append({"pipeline_class":pc,"n":n,"agree":k,
                 "agreement_pct":round(k/n*100,1),
                 "wilson_ci":f"[{lo*100:.1f}-{hi*100:.1f}%]"})
rows.append({"pipeline_class":"MULTICLASS_OVERALL","n":n_m,"agree":k_m,
             "agreement_pct":round(k_m/n_m*100,1),
             "wilson_ci":f"[{lo_m*100:.1f}-{hi_m*100:.1f}%]"})
rows.append({"pipeline_class":"BINARY_BREAK_OVERALL","n":n_b,"agree":k_b,
             "agreement_pct":round(k_b/n_b*100,1),
             "wilson_ci":f"[{lo_b*100:.1f}-{hi_b*100:.1f}%]"})
s=pd.DataFrame(rows); s["multiclass_kappa"]=round(kp_m,4); s["binary_kappa"]=round(kp_b,4)
s.to_csv(OUT / "exp2_prompt_assisted_comparison_summary.csv", index=False)

dis=df[~df["multiclass_agree"]]
print(f"\ndisagreements {len(dis)}")
for r in dis.head(30).itertuples():
    print(f"  {r.transition_id}: review={r.prompt_class} pipeline={r.change_type_fixed}")
    print(f"     removed={r.actual_n_removed} added={r.actual_n_added} | {str(r.reason)[:80]}")
dis.to_csv(OUT / "exp2_prompt_assisted_disagreements.csv", index=False)

(OUT / "exp2_prompt_assisted_review_README.md").write_text(f"""# exp2 — ABI diff item-by-item review

## Method
 5 evidence  . withhold the pipeline class.
  n_removed / n_added require copied evidence counts to verify integrity.
 disagreements  aggregation .

## results
-  : {len(df)}
- multiclass agreement: {k_m}/{n_m} = {k_m/n_m*100:.1f}% [{lo_m*100:.1f}-{hi_m*100:.1f}%], kappa {kp_m:.3f}
- binary break agreement: {k_b}/{n_b} = {k_b/n_b*100:.1f}% [{lo_b*100:.1f}-{hi_b*100:.1f}%], kappa {kp_b:.3f}
- disagreements: {len(dis)}

## judgment distribution
{df["prompt_class"].value_counts().to_string()}

# Processing step.
MIXED_ADD_REMOVE pipeline   multiclass  
FUNCTION_REMOVED , binary break break .
""", encoding="utf-8")

print("\n:")
for f in sorted(OUT.glob("exp2_prompt_assisted_*")): print(f"  {f.name}")
