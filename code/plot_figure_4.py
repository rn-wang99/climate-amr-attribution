#!/usr/bin/env python3
"""Plot Figure 4 aggregate burden panels from the six supplied tables."""
import argparse
from pathlib import Path
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np
from _common import ROOT, COLORS, PHENOTYPES, forest, read, save

def plot(pdf):
    # a: four burden measures and the deaths directional probability.
    burden = read("Figure_4a_global_burden.csv")
    probability = read("Figure_4a_directional_probability.csv")
    fig, axes = plt.subplots(1, 5, figsize=(17, 5), gridspec_kw={"width_ratios": [1, 1, 1, 1, .8]})
    for ax, metric, unit in zip(axes[:4], ["deaths", "dalys", "vsl", "hc"],
                                ["Thousand", "Million", "US$ billion", "US$ billion"]):
        d = burden[burden.metric == metric].set_index("phenotype").loc[PHENOTYPES].reset_index()
        forest(ax, d, "phenotype", title=metric.upper(), unit=unit)
    d = probability.set_index("phenotype").loc[PHENOTYPES].reset_index()
    axes[4].barh(np.arange(len(d)), d.pr_deaths_gt0, color=[COLORS.get(p, "#bbb") for p in d.phenotype])
    axes[4].set(yticks=np.arange(len(d)), yticklabels=d.phenotype,
                xlim=(0, 1), xlabel="Pr(Δdeaths > 0)")
    axes[4].invert_yaxis()
    fig.suptitle("Figure 4a · global burden, 1999–2021")
    save(pdf, fig)

    # b/c: country rates are shown as ranked country displays. Country boundary
    # geometry is not distributed; the numerical values match the map inputs.
    country = read("Figure_4bc_country_burden.csv")
    cumulative = read("Figure_4bc_cumulative_burden.csv")
    emergence = read("Figure_4bc_emergence_years.csv")
    leaders = read("Figure_4bc_top6_contributors.csv")
    for metric, column, scale in [("deaths", "deaths_rate_net_per_100k_py", "Thousand"),
                                  ("dalys", "dalys_rate_net_per_100k_py", "Thousand")]:
        fig, axes = plt.subplots(2, 3, figsize=(15, 9), gridspec_kw={"width_ratios": [1.25, 1, 1]})
        for row, phenotype in enumerate(["CR-Ab", "CR-Kp"]):
            color = COLORS[phenotype]
            d = country[country.phenotype == phenotype].sort_values(column)
            axes[row, 0].barh(d.country_code, d[column], color=color, height=.8)
            axes[row, 0].tick_params(axis="y", labelsize=5)
            axes[row, 0].set(xlabel=f"{metric} per 100,000 person-years", title=f"{phenotype} · country rates")
            d = cumulative[(cumulative.phenotype == phenotype) & (cumulative.metric == metric)].sort_values("year")
            x = d.year.to_numpy(float)
            axes[row, 1].fill_between(x, d.q025_scaled.to_numpy(float), d.q975_scaled.to_numpy(float),
                                      alpha=.14, color=color)
            axes[row, 1].fill_between(x, d.q25_scaled.to_numpy(float), d.q75_scaled.to_numpy(float),
                                      alpha=.24, color=color)
            axes[row, 1].plot(x, d.median_scaled, color=color)
            annotation = emergence[(emergence.phenotype == phenotype) & (emergence.metric == metric)]
            if len(annotation) and np.isfinite(annotation.emergence_year.iloc[0]):
                year = int(annotation.emergence_year.iloc[0])
                axes[row, 1].axvline(year, color="#777", ls=":", lw=1)
                axes[row, 1].text(year, axes[row, 1].get_ylim()[1], str(year), ha="center", va="top")
            axes[row, 1].axhline(0, color="#aaa", lw=.7)
            axes[row, 1].set(xlabel="Year", ylabel=d.unit.iloc[0], title=f"{phenotype} · cumulative {metric}")
            d = leaders[(leaders.phenotype == phenotype) & (leaders.metric.str.lower() == metric)]
            axes[row, 2].barh(d.country_code, d.value_scaled, color=color)
            axes[row, 2].invert_yaxis()
            axes[row, 2].set(xlabel=scale, title=f"{phenotype} · leading countries")
        fig.suptitle(f"Figure 4{'b' if metric == 'deaths' else 'c'} · attributable {metric}")
        save(pdf, fig)

