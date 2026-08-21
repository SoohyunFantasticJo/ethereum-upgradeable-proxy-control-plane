from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'figures' / 'fig0_framework.png'
PDF = ROOT / 'figures' / 'fig0_framework.pdf'

fig, ax = plt.subplots(figsize=(14, 3.8), dpi=180)
ax.set_xlim(0, 14)
ax.set_ylim(0, 3.8)
ax.axis('off')

# Helpers

def box(x, y, w, h, text, fontsize=9.0, lw=0.9, ls='solid', fc='0.97', ec='0.25', radius=0.08, weight='normal'):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.03,rounding_size={radius}",
                       linewidth=lw, linestyle=ls, facecolor=fc, edgecolor=ec)
    ax.add_patch(p)
    ax.text(x+w/2, y+h/2, text, ha='center', va='center', fontsize=fontsize,
            fontweight=weight, linespacing=1.12)
    return p

def arrow(x1, y1, x2, y2, lw=0.9):
    a = FancyArrowPatch((x1,y1),(x2,y2), arrowstyle='-|>', mutation_scale=10,
                        linewidth=lw, color='0.35', shrinkA=2, shrinkB=2)
    ax.add_patch(a)
    return a

# Core outer frame
core = FancyBboxPatch((0.06, 1.48), 13.88, 2.22, boxstyle="round,pad=0.03,rounding_size=0.12",
                      linewidth=1.25, facecolor='white', edgecolor='0.35')
ax.add_patch(core)
ax.text(7.0, 3.58, 'Deterministic core measurement framework', ha='center', va='center',
        fontsize=12, fontweight='bold')

# Row 1
b0 = box(0.25, 2.55, 2.70, 0.70,
         'Evidence inputs\nERC-1967 events, slots, runtime code, direct\ntransactions, ABIs/source, age', fontsize=8.3)
b1 = box(3.35, 2.55, 2.85, 0.70,
         '1  Population construction\n1,973,215 event candidates\n-> 46,811 direct-activity-filtered records', fontsize=8.4)
b2 = box(6.55, 2.55, 2.80, 0.70,
         '2  Proxy typing\nUUPS / Transparent / Beacon /\nCustom-Opaque / unresolved', fontsize=8.4)
b3 = box(9.75, 2.55, 3.75, 0.70,
         '3  Authority resolution\nType-specific first hop -> supported terminal\ncontroller; unresolved retained', fontsize=8.4)
arrow(2.95, 2.90, 3.35, 2.90)
arrow(6.20, 2.90, 6.55, 2.90)
arrow(9.35, 2.90, 9.75, 2.90)

# Down and row 2
arrow(11.62, 2.55, 11.62, 2.25)
arrow(11.62, 2.25, 5.10, 2.25)
arrow(5.10, 2.25, 5.10, 2.04)

b4 = box(1.75, 1.62, 3.35, 0.58,
         '4  Evidence-separated analyses\nABI/owner heuristic; Beacon-aware lineages;\ndeterministic ABI-transition classes', fontsize=8.4)
b5 = box(5.45, 1.62, 3.45, 0.58,
         '5  Statistical evaluation\nCluster bootstrap; no-assumption bounds;\nregression; temporal/metric sensitivities', fontsize=8.4)
b6 = box(9.25, 1.62, 4.20, 0.58,
         '6  Claim units and outputs\nrecord / attributed record / lineage / transition /\ncontroller address; incremental validity vs activity', fontsize=8.25)
arrow(5.10, 1.91, 5.45, 1.91)
arrow(8.90, 1.91, 9.25, 1.91)

# Auxiliary frame
aux = FancyBboxPatch((0.90, 0.08), 12.20, 1.16, boxstyle="round,pad=0.03,rounding_size=0.09",
                     linewidth=1.25, linestyle=(0,(4,4)), facecolor='white', edgecolor='0.35')
ax.add_patch(aux)
ax.text(7.0, 1.11, 'Auxiliary construct diagnostics (auditable; not substituted for deterministic core labels)',
        ha='center', va='center', fontsize=10.1, fontweight='bold')

# Aux boxes
x0=1.15; gap=0.20; widths=[2.55,2.65,3.25,2.65]
labels=[
    'Deterministic UUPS\nsource-pattern diagnostic\n(240 implementations)',
    'Automated source-level\ngating classifier\n(1,098 function-domain records)',
    'Prompt-constrained Opus 5 audits\nABI difference: 100\nowner-positive: 100; pipeline-negative: 100',
    'Deterministic source/RPC\naddress comparison\n(189 records)',
]
xs=[x0]
for i in range(1,4): xs.append(xs[-1]+widths[i-1]+gap)
for i,(x,w,lbl) in enumerate(zip(xs,widths,labels)):
    box(x,0.27,w,0.60,lbl,fontsize=8.0,fc='1.0',ec='0.35',radius=0.06)
    if i>0:
        arrow(xs[i-1]+widths[i-1],0.57,x,0.57)

fig.subplots_adjust(left=0.005,right=0.995,top=0.99,bottom=0.01)
fig.savefig(OUT, dpi=220, bbox_inches='tight', pad_inches=0.03)
fig.savefig(PDF, bbox_inches='tight', pad_inches=0.03)
print(OUT)
