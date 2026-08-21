"""
Validation via independent cross-check.

Step 1: stratified sample across proxy_type x controller_type.
Step 2: for each sampled proxy, query Etherscan's independent proxy
        classification and compare to our detector.
Step 3: report agreement (precision proxy of detection) and dump
        disagreements for a small manual look.

Outputs:
  data/validation/sample.csv            (the stratified sample)
  data/validation/validation_results.csv (per-address comparison)
  data/validation/validation_summary.csv (agreement rates)
  data/validation/disagreements.csv     (cases to eyeball, hopefully few)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from validate.etherscan_client import EtherscanClient  # noqa: E402

OUT = ROOT / "data" / "validation"
OUT.mkdir(parents=True, exist_ok=True)

PROXY_LIKE = {"Transparent", "UUPS", "Beacon"}


def stratified_sample(proxies: pd.DataFrame, controllers: pd.DataFrame,
                      per_stratum: int, seed: int = 42) -> pd.DataFrame:
    df = proxies.merge(
        controllers[["proxy_address", "controller_type"]],
        on="proxy_address", how="left",
    )
    df["controller_type"] = df["controller_type"].fillna("Unresolved")
    parts = []
    for (pt, ct), grp in df.groupby(["proxy_type", "controller_type"]):
        n = min(per_stratum, len(grp))
        parts.append(grp.sample(n=n, random_state=seed))
    return pd.concat(parts).reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-stratum", type=int, default=30)
    ap.add_argument("--limit", type=int, default=None, help="cap total API calls (testing)")
    args = ap.parse_args()

    proxies = pd.read_parquet(ROOT / "data" / "processed" / "proxies.parquet")
    controllers = pd.read_parquet(ROOT / "data" / "processed" / "controllers.parquet")
    for d in (proxies, controllers):
        d["proxy_address"] = d["proxy_address"].str.lower()

    sample = stratified_sample(proxies, controllers, args.per_stratum)
    if args.limit:
        sample = sample.head(args.limit)
    sample.to_csv(OUT / "sample.csv", index=False)
    print(f"Stratified sample: {len(sample):,} across "
          f"{sample.groupby(['proxy_type','controller_type']).ngroups} strata")

    client = EtherscanClient()
    rows = []
    for i, (_, r) in enumerate(sample.iterrows(), 1):
        addr = r["proxy_address"]
        es = client.get_source(addr)
        es_proxy = client.is_proxy(es)
        es_impl = client.implementation(es)
        our_is_proxy = r["proxy_type"] in PROXY_LIKE
        our_impl = (r.get("implementation_address") or "")
        our_impl = our_impl.lower() if isinstance(our_impl, str) else ""

        # agreement on proxy/not-proxy
        if es_proxy is None:
            proxy_agree = None  # Etherscan can't say (unverified) -> excluded
        else:
            proxy_agree = (es_proxy == our_is_proxy)
        # agreement on implementation address (only when both present)
        if our_impl and es_impl:
            impl_agree = (our_impl == es_impl)
        else:
            impl_agree = None

        rows.append({
            "proxy_address": addr,
            "proxy_type": r["proxy_type"],
            "controller_type": r["controller_type"],
            "our_is_proxy": our_is_proxy,
            "es_proxy": es_proxy,
            "proxy_agree": proxy_agree,
            "our_impl": our_impl or None,
            "es_impl": es_impl,
            "impl_agree": impl_agree,
            "es_contract_name": es.get("ContractName"),
            "es_verified": client.verified(es),
        })
        if i % 25 == 0 or i == len(sample):
            print(f"  {i}/{len(sample)} checked")

    res = pd.DataFrame(rows)
    res.to_csv(OUT / "validation_results.csv", index=False)

    # ---- summary ----
    proxy_judgable = res[res["proxy_agree"].notna()]
    impl_judgable = res[res["impl_agree"].notna()]
    summary = {
        "n_sample": len(res),
        "n_proxy_judgable": len(proxy_judgable),
        "proxy_agreement_rate": round(proxy_judgable["proxy_agree"].mean(), 4) if len(proxy_judgable) else None,
        "n_impl_judgable": len(impl_judgable),
        "impl_agreement_rate": round(impl_judgable["impl_agree"].mean(), 4) if len(impl_judgable) else None,
        "es_unverified_n": int(res["es_proxy"].isna().sum()),
    }
    pd.DataFrame([summary]).to_csv(OUT / "validation_summary.csv", index=False)

    # per proxy_type agreement
    by_type = (proxy_judgable.groupby("proxy_type")["proxy_agree"]
               .agg(["count", "mean"]).rename(columns={"mean": "agreement_rate"}))
    by_type.to_csv(OUT / "validation_by_proxy_type.csv")

    # disagreements to eyeball
    dis = res[(res["proxy_agree"] == False) | (res["impl_agree"] == False)]
    dis.to_csv(OUT / "disagreements.csv", index=False)

    print("\n=== validation summary ===")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print("\n=== agreement by proxy_type ===")
    print(by_type.to_string())
    print(f"\ndisagreements to review: {len(dis)} (data/validation/disagreements.csv)")


if __name__ == "__main__":
    main()
