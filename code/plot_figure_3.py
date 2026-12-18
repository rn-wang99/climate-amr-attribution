#!/usr/bin/env python3
"""Plot numerical panels for manuscript Figure 3 from aggregate tables."""
import argparse
from pathlib import Path
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _common import ROOT, PHENOTYPES, COLORS, forest, read, save

def plot(pdf):
    d=read("Figure_3/panels_a_b/Figure_3ab_global_resistance_attribution.csv")
    d["phenotype"] = pd.Categorical(d["phenotype"], PHENOTYPES, ordered=True)
    d = d.sort_values("phenotype")
    specifications=[
        ("r_factual_pct_median","r_factual_pct_q025","r_factual_pct_q975","Factual resistance","%"),
        ("r_histnat_pct_median","r_histnat_pct_q025","r_histnat_pct_q975","Counterfactual resistance","%"),
        ("delta_r_pp_median","delta_r_pp_q025","delta_r_pp_q975","Attributable resistance difference","Percentage points"),
        ("af_amr_pct_median","af_amr_pct_q025","af_amr_pct_q975","Reportable attributable fractions","%")]
    fig,axes=plt.subplots(2,2,figsize=(11,7))
    for ax,(est,lo,hi,title,unit) in zip(axes.flat,specifications):
        g=d
        if est.startswith("af_"):
            g=d[d.af_reportable.astype(str).str.lower()=="true"]
        forest(ax,g,"phenotype",est,lo,hi,title,unit)
    save(pdf,fig)
    d=read("Figure_3/panel_c/Figure_3c_country_resistance_attribution.csv")
    fig,axes=plt.subplots(1,2,figsize=(12,20))
    for ax,p in zip(axes,["CR-Ab","CR-Kp"]):
        g=d[d.phenotype==p].sort_values("country_code")
        forest(ax,g,"country_code","delta_r_pp_median","delta_r_pp_q025","delta_r_pp_q975",
               p+" country estimates","Attributable difference (percentage points)")
        ax.tick_params(axis="y",labelsize=6)
    save(pdf,fig)
    d=read("Figure_3/panel_d/Figure_3d_shapley_summary.csv")
    fig,axes=plt.subplots(2,3,figsize=(12,7))
    for ax,p in zip(axes.flat,PHENOTYPES):
        forest(ax,d[d.phenotype==p],"climate_factor","contribution_median_pp",
               "contribution_q025_pp","contribution_q975_pp",p,"Shapley contribution (percentage points)")
    save(pdf,fig)
    d=read("Figure_3e_climate_zone_summary.csv")
    fig,axes=plt.subplots(1,2,figsize=(11,6))
    forest(axes[0],d[d.panel=="zone"],"label",title="Climate-zone summaries",unit="Percentage points")
    forest(axes[1],d[d.panel=="contrast"],"phenotype",title="Tropical minus temperate",unit="Percentage points")
    save(pdf,fig)

