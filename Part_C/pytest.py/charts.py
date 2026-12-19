"""Matplotlib chart functions for Part C."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


METRO_CITIES = ["Bengaluru", "Delhi", "Hyderabad", "Mumbai"]


def chart_city_bar(tickets):
    """Return mean resolution time bars for the four metro cities."""
    means = (
        tickets.loc[tickets["city"].isin(METRO_CITIES)]
        .groupby("city")["resolution_hours"]
        .mean()
        .reindex(METRO_CITIES)
    )
    fig, ax = plt.subplots()
    ax.bar(means.index, means.values)
    ax.set_ylim(bottom=0)
    ax.set_xlabel("City")
    ax.set_ylabel("Mean resolution hours")
    ax.set_title(
        f"Mean resolution time: {means.min():.1f}-{means.max():.1f} hours"
    )
    fig.tight_layout()
    return fig


def chart_resolution_hist(tickets):
    """Return a histogram of resolution times."""
    fig, ax = plt.subplots()
    ax.hist(tickets["resolution_hours"].dropna(), bins=20)
    ax.set_xlabel("Resolution hours")
    ax.set_ylabel("Tickets")
    ax.set_title(f"Resolution distribution: {len(tickets):d} closed tickets")
    fig.tight_layout()
    return fig


def chart_corr_heatmap(features):
    """Return a heatmap of numeric feature correlations."""
    numeric_features = features.select_dtypes(include="number")
    correlation = numeric_features.corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(correlation, ax=ax, cmap="coolwarm", center=0)
    ax.set_title(f"Feature correlation matrix: {correlation.shape[0]} variables")
    fig.tight_layout()
    return fig
