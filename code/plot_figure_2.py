#!/usr/bin/env python3
"""Plot numerical panels for manuscript Figure 2 from aggregate tables."""
import json
from pathlib import Path
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _common import ROOT, PHENOTYPES, COLORS, read, save

def plot(pdf):
    d=read("Figure_2/panel_a/Figure_2a_time_trends.csv")
    # This table contains cross-country quartiles, not a 95% uncertainty interval.
    fig,axes=plt.subplots(2,2,figsize=(10,7))
    for ax,(variable,g) in zip(axes.flat,[(v, d[d.variable == v]) for v in ("TMP", "PREC", "HUM", "WET")]):
        g=g.sort_values("year")
        # Country-level GCM medians, summarised across countries within year.
        x = g.year.to_numpy()
        color = g.colour.iloc[0]
        boxes = [dict(med=r.median, q1=r.q25, q3=r.q75, whislo=r.whislo,
                      whishi=r.whishi, fliers=json.loads(r.fliers)) for r in g.itertuples()]
        ax.bxp(boxes, positions=x, widths=.55, manage_ticks=False, showcaps=False,
               boxprops=dict(color=color), whiskerprops=dict(color=color),
               medianprops=dict(color=color), flierprops=dict(marker=".", markersize=2,
               markeredgecolor=color, alpha=.35))
        ax.plot(x, g["median"], color=color, linewidth=1)
        ax.set_xticks(x[1::5])
        ax.set(title=variable,xlabel="Year",ylabel=g.unit.iloc[0])
        ax.axhline(0,color="#aaa",lw=.7)
    fig.suptitle("Figure 2a: annual country distributions (boxes: IQR; whiskers: within 1.5 IQR)")
    save(pdf,fig)
    d=read("Figure_2/panel_b/Figure_2b_regional_period_means.csv")
    fig,axes=plt.subplots(2,2,figsize=(12,9))
    for ax,(v,g) in zip(axes.flat,[(v, d[d.variable == v]) for v in ("TMP", "PREC", "HUM", "WET")]):
        y = np.arange(len(g))
        ax.hlines(y, g.ensemble_min, g.ensemble_max, color="0.7", label="GCM range")
        ax.hlines(y, g.ensemble_iqr_low, g.ensemble_iqr_high, lw=4, label="GCM IQR")
        ax.scatter(g.ensemble_median, y, s=20, zorder=3, label="GCM median")
        ax.set_yticks(y, g.region_short)
        ax.invert_yaxis()
        ax.set_title(v)
        ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(.5, 0), ncol=3)
    save(pdf,fig)
    d=read("Figure_2/panel_c/Figure_2c_country_climate_contrasts.csv")
    fig,axes=plt.subplots(2,2,figsize=(11,7))
    for ax,v in zip(axes.flat,["TMP","PREC","HUM","WET"]):
        val=d[v+"_median"].to_numpy()
        m = {"TMP": 2, "PREC": 200, "HUM": 2, "WET": 30}[v]
        pts=ax.scatter(d.cov_lon,d.cov_lat,c=val,cmap="RdBu_r",vmin=-m,vmax=m,s=18)
        agree = d[v+"_sign_agreement_n"] >= 5
        ax.scatter(d.cov_lon[agree], d.cov_lat[agree], c="black", s=2, label="≥5/6 GCMs agree")
        ax.legend(fontsize=7)
        ax.set(title=v,xlabel="Longitude",ylabel="Latitude")
        fig.colorbar(pts,ax=ax,label="Country median contrast")
    fig.suptitle("Figure 2c: country-coordinate reconstruction (not a boundary map)")
    save(pdf,fig)


if __name__ == "__main__":
    with PdfPages("Figure_2.pdf") as pdf:
        plot(pdf)
