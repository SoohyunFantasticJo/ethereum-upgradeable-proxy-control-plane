"""Regenerate the seven manuscript data figures from artifact tables.

The framework diagram (fig0_framework.pdf) is a conceptual figure supplied
with the manuscript and is copied into ``figures/``. All data-dependent
figures below are generated from tidy CSV files included in ``data/tables``.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TAB = ROOT / "data" / "tables"
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9,
    "axes.titlesize": 9,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "figure.dpi": 180,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.spines.top": False,
    "axes.spines.right": False,
})
BLUE = "#1f77b4"


def save(fig: plt.Figure, name: str) -> None:
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    print(f"wrote figures/{name}.pdf and .png")


def fig1_proxy_types() -> None:
    df = pd.read_csv(TAB / "table_a_proxy_types.csv")
    label_map = {"EOA/NonContract": "Snapshot-\nunresolved"}
    labels = [label_map.get(x, x) for x in df["proxy_type"]]
    vals = df["n_proxies"].to_numpy()
    pcts = df["pct"].to_numpy()
    fig, ax = plt.subplots(figsize=(4.0, 2.55))
    bars = ax.bar(np.arange(len(vals)), vals, color=BLUE)
    ax.set_title("Proxy-type classification (N=46,811)")
    ax.set_ylabel("Candidate addresses")
    ax.set_xticks(np.arange(len(vals)))
    ax.set_xticklabels(labels, rotation=18, ha="right")
    ax.set_ylim(0, max(vals) * 1.17)
    for b, v, p in zip(bars, vals, pcts):
        ax.text(b.get_x() + b.get_width()/2, v + max(vals)*0.015,
                f"{int(v):,}\n({p:.2f}%)", ha="center", va="bottom", fontsize=6.3)
    ax.legend([bars[0]], ["Candidate addresses"], loc="upper center",
              bbox_to_anchor=(0.5, -0.26), frameon=False)
    save(fig, "fig1_proxy_types")


def fig2_controller_types() -> None:
    df = pd.read_csv(TAB / "table_b_controller_types.csv")
    label_map = {
        "UUPS-Opaque": "Controller-unresolved\nUUPS status",
        "DAO/Governor": "DAO/Governor",
    }
    labels = [label_map.get(x, x) for x in df["controller_type"]]
    vals = df["n_proxies"].to_numpy()
    pcts = df["pct"].to_numpy()
    y = np.arange(len(vals))
    fig, ax = plt.subplots(figsize=(4.1, 2.55))
    bars = ax.barh(y, vals, color=BLUE)
    ax.invert_yaxis()
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Processed records")
    ax.set_title("Controller categories and unresolved-attribution status (N=39,628)")
    ax.set_xlim(0, max(vals)*1.25)
    for b, v, p in zip(bars, vals, pcts):
        ax.text(v + max(vals)*0.012, b.get_y()+b.get_height()/2,
                f"{int(v):,} ({p:.1f}%)", va="center", fontsize=6.2)
    ax.legend([bars[0]], ["Processed records"], loc="upper center",
              bbox_to_anchor=(0.5, -0.23), frameon=False)
    save(fig, "fig2_controller_types")


def fig3_activity_by_ctrl() -> None:
    df = pd.read_csv(TAB / "mc6_descriptive_ci.csv")
    order = ["EOA", "Contract/Other", "Safe", "Timelock", "DAO/Governor"]
    df = df.set_index("controller_type").loc[order].reset_index()
    x = np.arange(len(df))
    med = df["median_tx"].to_numpy(float)
    lo = df["ci95_lo"].to_numpy(float)
    hi = df["ci95_hi"].to_numpy(float)
    fig, ax = plt.subplots(figsize=(4.1, 2.65))
    ax.errorbar(x, med, yerr=[med-lo, hi-med], fmt="o", capsize=3,
                markersize=4, linewidth=1, color=BLUE,
                label="Median direct transactions (95% bootstrap CI)")
    ax.set_xticks(x)
    ax.set_xticklabels(order, rotation=18, ha="right")
    ax.set_ylabel("Direct transactions")
    ax.set_title("Direct activity by observable controller category")
    ax.set_ylim(0, max(hi)*1.18)
    for i, row in df.iterrows():
        ax.text(i, row.median_tx + max(hi)*0.025,
                f"{row.median_tx:g}\n[{row.ci95_lo:g}, {row.ci95_hi:g}]",
                ha="center", va="bottom", fontsize=6.3)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.27), frameon=False)
    save(fig, "fig3_activity_by_ctrl")


def fig4_pbs() -> None:
    row = pd.read_csv(TAB / "table_d_pbs_distribution.csv").iloc[0]
    labels = ["All PBS-eligible\nrecords", "At least 2\ndomains", "At least 3\ndomains"]
    counts = [int(row.pbs_eq_1_count), int(row.pbs_eq_1_domains_ge2_count),
              int(row.pbs_eq_1_domains_ge3_count)]
    denoms = [int(row.n_proxies), int(row.pbs_eq_1_domains_ge2_total),
              int(row.pbs_eq_1_domains_ge3_total)]
    rates = [100*c/d for c,d in zip(counts,denoms)]
    fig, ax = plt.subplots(figsize=(4.1, 2.65))
    bars = ax.bar(np.arange(3), rates, color=BLUE)
    ax.set_title("PBS saturation in the 39,699-record PBS-eligible set")
    ax.set_ylabel("Records with PBS = 1 (%)")
    ax.set_xticks(np.arange(3)); ax.set_xticklabels(labels)
    ax.set_ylim(0, max(rates)*1.2)
    for b, c, d, r in zip(bars, counts, denoms, rates):
        ax.text(b.get_x()+b.get_width()/2, r+1.2,
                f"{r:.1f}%\n({c:,}/{d:,})", ha="center", va="bottom", fontsize=6.4)
    ax.legend([bars[0]], ["PBS = 1"], loc="upper center",
              bbox_to_anchor=(0.5, -0.26), frameon=False)
    save(fig, "fig4_pbs")


def fig5_upgrade_history() -> None:
    df = pd.read_csv(TAB / "figure_upgrade_lineage_signals.csv")
    # Display in the manuscript order, top to bottom.
    y = np.arange(len(df))
    rates = df["rate_pct"].to_numpy(float)
    fig, ax = plt.subplots(figsize=(4.2, 2.75))
    bars = ax.barh(y, rates, color=BLUE)
    ax.invert_yaxis()
    ax.set_yticks(y); ax.set_yticklabels(df["label"])
    ax.set_xlabel("Lineages with at least one signal (%)")
    ax.set_title("ABI-compatibility and transparency signals in unique lineages")
    ax.set_xlim(0, 100)
    for b, row in zip(bars, df.itertuples(index=False)):
        ax.text(row.rate_pct+1.0, b.get_y()+b.get_height()/2,
                f"{row.rate_pct:.1f}% ({int(row.count):,}/{int(row.denominator):,})",
                va="center", fontsize=5.8)
    ax.legend([bars[0]], ["Unique-lineage prevalence"], loc="upper center",
              bbox_to_anchor=(0.5, -0.23), frameon=False)
    save(fig, "fig5_upgrade_history")


def fig6_concentration() -> None:
    df = pd.read_csv(TAB / "figure_controller_concentration.csv")
    labels = ["Direct activity\nonly", "Candidate MCE\nbaseline",
              "Candidate MCE\ntype-axis-defined"]
    vals = df["gini"].to_numpy(float)
    fig, ax = plt.subplots(figsize=(4.1, 2.65))
    bars = ax.bar(np.arange(3), vals, color=BLUE)
    ax.set_title("Controller-level concentration of direct activity and candidate MCE")
    ax.set_ylabel("Gini coefficient")
    ax.set_xticks(np.arange(3)); ax.set_xticklabels(labels)
    ax.set_ylim(0, 0.72)
    for b, row in zip(bars, df.itertuples(index=False)):
        ax.text(b.get_x()+b.get_width()/2, row.gini+0.012,
                f"{row.gini:.4f}\n$N_{{50}}$={int(row.n50)}",
                ha="center", va="bottom", fontsize=6.3)
    ax.legend([bars[0]], ["Controller-level Gini coefficient"], loc="upper center",
              bbox_to_anchor=(0.5, -0.27), frameon=False)
    save(fig, "fig6_concentration")


def fig7_validation() -> None:
    df = pd.read_csv(TAB / "figure_external_agreement.csv")
    y = np.arange(len(df))
    rate = df["rate_pct"].to_numpy(float)
    lo = df["ci_low"].to_numpy(float)
    hi = df["ci_high"].to_numpy(float)
    fig, ax = plt.subplots(figsize=(4.2, 2.65))
    ax.errorbar(rate, y, xerr=[rate-lo, hi-rate], fmt="o", capsize=3,
                markersize=4, linewidth=1, color=BLUE, label="Observed agreement")
    ax.set_yticks(y); ax.set_yticklabels(df["comparison"])
    ax.invert_yaxis()
    ax.set_xlim(88, 100.6)
    ax.set_xlabel("Agreement with external information (%)")
    ax.set_title("Agreement for classified standard-proxy records")
    for x, yy, a, n in zip(rate, y, df["agreement"], df["denominator"]):
        ax.text(min(x+0.15,100.08), yy-0.13, f"{int(a)}/{int(n)}", fontsize=6.1)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), frameon=False)
    save(fig, "fig7_validation")


def main() -> None:
    fig1_proxy_types(); fig2_controller_types(); fig3_activity_by_ctrl()
    fig4_pbs(); fig5_upgrade_history(); fig6_concentration(); fig7_validation()


if __name__ == "__main__":
    main()
