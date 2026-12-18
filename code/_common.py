import os
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "amr-figures-mpl"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PHENOTYPES = ["CR-Ab", "CR-Kp", "3GCR-Kp", "CR-Pa", "CR-Ec", "3GCR-Ec"]
COLORS = {"CR-Ab": "#B45D66", "CR-Kp": "#5F8FA8"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})

def read(name):
    return pd.read_csv(DATA / Path(name).name, dtype={"country_code": str})

def forest(ax, frame, label, estimate="median", lower="q025", upper="q975", title="", unit=""):
    frame = frame.reset_index(drop=True)
    for i, row in frame.iterrows():
        mid, lo, hi = [float(row[k]) for k in (estimate, lower, upper)]
        if not np.isfinite([mid, lo, hi]).all():
            continue
        color = COLORS.get(str(row.get("phenotype", "")), "#65747E")
        ax.hlines(i, lo, hi, color=color, lw=1.3)
        ax.plot(mid, i, "o", color=color, ms=3)
    ax.set_yticks(np.arange(len(frame)), frame[label].astype(str))
    ax.invert_yaxis()
    ax.axvline(0, color="#b0b0b0", lw=.7)
    ax.set(title=title, xlabel=unit)
    ax.grid(axis="x", alpha=.15)

def save(pdf, fig):
    fig.tight_layout()
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)
