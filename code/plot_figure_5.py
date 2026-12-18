#!/usr/bin/env python3
"""Plot numerical panels for manuscript Figure 5 from aggregate tables."""
import argparse
from pathlib import Path
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _common import ROOT, PHENOTYPES, COLORS, forest, read, save


def plot(pdf):
    for panel,label,unit in [
        ("a","capacity_group","Signed attributable rate per 100,000 person-years"),
        ("b","component","Low-minus-high rate difference per 100,000 person-years")]:
        name="capacity_group_rates" if panel=="a" else "capacity_decomposition"
        d=read(f"Figure_5/panel_{panel}/Figure_5{panel}_{name}.csv")
        groups=list(d.groupby(["phenotype","metric"],sort=False))
        fig,axes=plt.subplots(2,2,figsize=(12,8))
        for ax,((p,metric),g) in zip(axes.flat,groups):
            forest(ax,g,label,title=p+" / "+metric,unit=unit)
        save(pdf,fig)
    d=read("Figure_5/panel_c/Figure_5c_concentration_curves.csv")
    fig,axes=plt.subplots(2,2,figsize=(10,8))
    for ax,((p,metric),g) in zip(axes.flat,d.groupby(["phenotype","metric"],sort=False)):
        g=g.sort_values("cumulative_person_year_share");x=g.cumulative_person_year_share.to_numpy(float)
        ax.fill_between(x,g.q025.to_numpy(float),g.q975.to_numpy(float),alpha=.2)
        ax.fill_between(x,g.q25.to_numpy(float),g.q75.to_numpy(float),alpha=.2)
        ax.plot(x,g["median"],color=COLORS.get(p,"#65747E"));ax.plot([0,1],[0,1],":",color="#888")
        ax.set(title=p+" / "+metric,xlabel="Cumulative person-year share",ylabel="Cumulative gross-positive burden share")
    save(pdf,fig)
    d=read("Figure_5/panel_d/Figure_5d_responsibility_estimands.csv")
    d["label"]=d.phenotype+" / "+d.metric
    fig,axes=plt.subplots(1,2,figsize=(10,5))
    for ax,prefix,title in zip(axes,["signed_spearman","ci"],
                               ["Signed Spearman correlation","Concentration index"]):
        forest(ax,d,"label",prefix+"_median",prefix+"_q025",prefix+"_q975",title,"")
    save(pdf,fig)
