"""Recompute manuscript checkpoints from artifact outputs and fail on missing inputs or numerical mismatches."""
import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

MIN_CHECKS_DEFAULT = 11


def _ratio_patterns(k, n):
    """k/n        """
    pct = k / n * 100
    pats = [
        rf"{k}\s*/\s*{n}",
        rf"{k}\s*/\s*{n}\s*=",
    ]
    # Processing step.
    pats.append(rf"{pct:.1f}\s*%")
    if abs(pct - round(pct)) < 1e-9:
        pats.append(rf"{int(round(pct))}\.0\s*%")
        pats.append(rf"{int(round(pct))}\s*%")
    return pats


def _count_patterns(c):
    """       .
     ·   \b    ."""
    cs = f"{c:,}"
    return [
        rf"(?<![0-9]){c}(?![0-9])",          #  
        rf"(?<![0-9]){cs.replace(',', '[,]?')}(?![0-9])",
        rf"\|\s*{c}\s*\|",
    ]



def resolve_root(arg):
    if arg:
        return Path(arg)
    return Path(__file__).resolve().parent.parent.parent


class Checker:
    def __init__(self, root, doc_text):
        self.root = root
        self.doc = doc_text
        self.rows = []
        self.errors = []

    def load(self, rel):
        p = self.root / rel
        if not p.exists():
            self.errors.append(f"  : {rel}")
            return None
        return pd.read_csv(p)

    def add(self, name, source, computed, patterns, note="", optional=False):
        """patterns     .
        optional=True       aggregation ."""
        found = any(re.search(p, self.doc) for p in patterns)
        if found:
            result = "PASS"
        elif optional:
            result = "NOT_IN_DOCUMENT"
        else:
            result = "FAIL"
        self.rows.append({
            "check_name": name,
            "source_file": source,
            "computed_value": str(computed),
            "expected_in_document": " | ".join(patterns)[:120],
            "result": result,
            "note": note,
        })
        return found

    def run(self):
        # exp2 Table T2
        t2 = self.load("experiments/exp2_revised_table_t2.csv")
        if t2 is not None:
            for m in ["NO_CHANGE", "ADDITION_ONLY", "FUNCTION_REMOVED", "SIGNATURE_CHANGED"]:
                s = t2[t2["measure"] == m]
                if not len(s):
                    self.errors.append(f"exp2_revised_table_t2.csv measure={m} ")
                    continue
                c = int(s.iloc[0]["count"])
                self.add(f"exp2_T2_{m}", "experiments/exp2_revised_table_t2.csv",
                         c, _count_patterns(c))

        # exp2 binary agreement
        v2 = self.load("validation/exp2_prompt_assisted_comparison_summary.csv")
        if v2 is not None:
            b = v2[v2["pipeline_class"] == "BINARY_BREAK_OVERALL"]
            if len(b):
                r = b.iloc[0]
                self.add("exp2_binary_agreement",
                         "validation/exp2_prompt_assisted_comparison_summary.csv",
                         f"{int(r['agree'])}/{int(r['n'])}",
                         _ratio_patterns(int(r["agree"]), int(r["n"])))
                self.add("exp2_binary_kappa",
                         "validation/exp2_prompt_assisted_comparison_summary.csv",
                         f"{float(r['binary_kappa']):.3f}",
                         [rf"kappa\s*{float(r['binary_kappa']):.3f}",
                          rf"κ\s*=\s*{float(r['binary_kappa']):.3f}"])
            m = v2[v2["pipeline_class"] == "MULTICLASS_OVERALL"]
            if len(m):
                r = m.iloc[0]
                self.add("exp2_multiclass_agreement",
                         "validation/exp2_prompt_assisted_comparison_summary.csv",
                         f"{int(r['agree'])}/{int(r['n'])}",
                         _ratio_patterns(int(r["agree"]), int(r["n"])))

        # Processing step.
        r3 = self.load("experiments/exp3_independent_address_recheck_189.csv")
        if r3 is not None:
            vc = r3["address_verdict"].value_counts()
            same = int(vc.get("SAME_ADDRESS", 0))
            diff = int(vc.get("DIFFERENT_ADDRESS", 0))
            unres = int(vc.get("UPGRADE_CONTROLLER_UNRESOLVED", 0))
            nauth = int(vc.get("NOT_OWNER_AUTHORIZED_UUPS", 0))
            dec = same + diff
            src = "experiments/exp3_independent_address_recheck_189.csv"
            self.add("exp3_same_address", src, same, _count_patterns(same))
            self.add("exp3_different_address", src, diff, _count_patterns(diff))
            self.add("exp3_controller_unresolved", src, unres, _count_patterns(unres))
            self.add("exp3_not_owner_authorized_uups", src, nauth, _count_patterns(nauth))
            self.add("exp3_same_rate", src, f"{same}/{dec}",
                     _ratio_patterns(same, dec))
            blocks = r3["snapshot_block"].dropna().unique()
            if len(blocks) == 1:
                b = int(blocks[0])
                self.add("exp3_recheck_block", src, b,
                         [rf"{b:,}".replace(",", r"[,]?"), rf"\b{b}\b"])

        # Processing step.
        pt = self.load("experiments/exp3_address_by_proxy_type_final.csv")
        if pt is not None:
            for _, row in pt.iterrows():
                if row["proxy_type"] == "TOTAL":
                    continue
                self.add(f"exp3_proxytype_{row['proxy_type']}",
                         "experiments/exp3_address_by_proxy_type_final.csv",
                         f"{int(row['same_address'])}/{int(row['decidable'])}",
                         _ratio_patterns(int(row["same_address"]), int(row["decidable"])),
                         note="Optional descriptive value; not required by manuscript v11.",
                         optional=True)

        # Processing step.
        dm = self.load("experiments/exp3_domain_by_address_recheck_final.csv")
        if dm is not None:
            top = dm.sort_values("decidable_unique_implementations",
                                 ascending=False).head(3)
            for _, row in top.iterrows():
                self.add(f"exp3_domain_{row['domain']}",
                         "experiments/exp3_domain_by_address_recheck_final.csv",
                         f"{int(row['same_address'])}/{int(row['decidable_unique_implementations'])}",
                         _ratio_patterns(int(row["same_address"]),
                                         int(row["decidable_unique_implementations"])),
                         note="Optional descriptive value; not required by manuscript v11.",
                         optional=True)

        # exp6
        m6 = self.load("experiments/exp6v4_missing_creation_summary.csv")
        if m6 is not None:
            r = m6.iloc[0]
            n = int(r["n_after_fix"])
            miss = int(r["n_creation_missing"])
            self.add("exp6_cohort_n",
                     "experiments/exp6v4_missing_creation_summary.csv", n,
                     _count_patterns(n))
            self.add("exp6_creation_missing",
                     "experiments/exp6v4_missing_creation_summary.csv", miss,
                     _count_patterns(miss))

        # exp1 UUPS onlyOwner
        e1 = self.load("experiments/exp1_uups_address_agreement_corrected.csv")
        if e1 is not None:
            p = e1[e1["subset"].str.contains("onlyOwner", case=False, na=False)]
            if len(p):
                r = p.iloc[0]
                self.add("exp1_uups_onlyowner_agreement",
                         "experiments/exp1_uups_address_agreement_corrected.csv",
                         f"{int(r['match'])}/{int(r['n'])}",
                         _ratio_patterns(int(r["match"]), int(r["n"])))

        # exp5
        m1 = self.load("experiments/exp5v2_table_m1_rank_similarity.csv")
        if m1 is not None:
            b = m1[m1["score"].str.contains("base", case=False, na=False)]
            if len(b):
                r = b.iloc[0]
                sp = float(r["spearman_vs_exp"])
                ov = int(r["top100_overlap"])
                self.add("exp5_exposure_mce_spearman",
                         "experiments/exp5v2_table_m1_rank_similarity.csv",
                         f"{sp:.4f}", [rf"{sp:.4f}", rf"{sp:.3f}"])
                self.add("exp5_top100_overlap",
                         "experiments/exp5v2_table_m1_rank_similarity.csv",
                         ov, _count_patterns(ov))

        # Processing step.
        rid = self.load("experiments/exp3_role_id_resolution.csv")
        if rid is not None:
            for _, row in rid.iterrows():
                c = int(row["count"])
                label = str(row["category"])[:30]
                self.add(f"exp3_role_{label}",
                         "experiments/exp3_role_id_resolution.csv", c,
                         _count_patterns(c))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("document")
    ap.add_argument("--package-root", default=None)
    ap.add_argument("--min-checks", type=int, default=MIN_CHECKS_DEFAULT)
    args = ap.parse_args()

    doc_path = Path(args.document)
    if not doc_path.exists():
        print(f"[]  : {doc_path}", file=sys.stderr)
        sys.exit(2)
    root = resolve_root(args.package_root)
    if not root.exists():
        print(f"[] package  : {root}", file=sys.stderr)
        sys.exit(2)

    doc = doc_path.read_text(encoding="utf-8")
    ck = Checker(root, doc)
    ck.run()

    lines = []
    def emit(s=""):
        print(s)
        lines.append(s)

    emit("=" * 78)
    emit(f"  ")
    emit(f"  : {doc_path.name}")
    emit(f"  package : {root}")
    emit(f"  : {datetime.now(timezone.utc).isoformat()}")
    emit("=" * 78)

    if ck.errors:
        emit("\n[ ]")
        for e in ck.errors:
            emit(f"  {e}")

    if not ck.rows:
        emit("\n[]   0.    .")
        sys.exit(3)

    df = pd.DataFrame(ck.rows)
    emit("")
    for r in df.itertuples():
        mark = {"PASS": "O", "NOT_IN_DOCUMENT": "-", "FAIL": "X"}[r.result]
        emit(f"  [{mark}] {r.check_name}")
        emit(f"        source   : {r.source_file}")
        emit(f"        computed : {r.computed_value}")
        if r.result != "PASS":
            emit(f"        expected : {r.expected_in_document}")
            if r.note:
                emit(f"        note     : {r.note}")

    n_total = len(df)
    n_pass = int((df["result"] == "PASS").sum())
    n_opt = int((df["result"] == "NOT_IN_DOCUMENT").sum())
    n_fail = int((df["result"] == "FAIL").sum())

    emit("")
    emit("=" * 78)
    emit(f" : {n_total}   : {n_pass}   "
         f" ( ): {n_opt}   : {n_fail}")

    rep = root / "reproducibility"
    rep.mkdir(parents=True, exist_ok=True)
    df.to_csv(rep / "document_number_check.csv", index=False)

    ok = True
    if n_total < args.min_checks:
        emit(f"[]   {n_total} <  {args.min_checks}")
        ok = False
    if ck.errors:
        emit("[]   ")
        ok = False
    if n_fail:
        emit(f"[] {n_fail}    ")
        ok = False

    if ok:
        emit("[]     ")

    (rep / "document_number_check.log").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    emit(f"\n:")
    emit(f"  {rep/'document_number_check.csv'}")
    emit(f"  {rep/'document_number_check.log'}")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
