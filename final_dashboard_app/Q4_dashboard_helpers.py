# ============================================================================
# Q4_dashboard_helpers.py
# 
# Q4 Author/Designer: Eve Nguyen
#   (integrated by Andrew Liu with the (technical/debugging) help of Microsoft Copilot)
#
# Question 4:
# Adolescent Fertility vs GDP per Capita
#
# This file contains:
#   1. Data preparation logic
#   2. Scatterplot creation
#   3. Correlation-over-time chart
#   4. Residual heatmap
#
# NOTE:
#   app.py owns the global dataframe.
#   NEVER read_csv() inside this helper file.
# ============================================================================

import numpy as np
import pandas as pd

import plotly.express as px
import plotly.graph_objects as go


# ============================================================================
# 1. CONSTANTS
# ============================================================================

Q4_GDP = "gdp_per_capita_const2010usd"

Q4_FERTILITY = "adolescent_fertility_per_1000_women"

Q4_COUNTRY = "Country Name"

Q4_COLORS = {
    "East Asia": "#0072B2",
    "Southeast Asia": "#C45112",
}

Q4_COUNTRY_CODES = [
    # East Asia
    "CHN",
    "JPN",
    "KOR",
    "MNG",
    "HKG",

    # Southeast Asia
    "IDN",
    "MYS",
    "PHL",
    "SGP",
    "THA",
    "VNM",
    "KHM",
    "LAO",
    "MMR",
    "BRN",
]


# ============================================================================
# 2. PREPARE ALL Q4 DATA ONCE
#
# PURPOSE:
#   Compute:
#       - yearly correlations
#       - regression lines
#       - fitted values
#       - residuals
#
# Called ONCE from app.py at startup.
# ============================================================================

def prepare_q4_data(df):

    q4_data = df.loc[
        df["Year"].between(1980, 2019)
        &
        df["Country Code"].isin(Q4_COUNTRY_CODES)
        &
        df["region"].isin(Q4_COLORS)
    ].copy()

    q4_totals = q4_data.groupby("Year").size()

    q4_pairs = q4_data.dropna(
        subset=[Q4_GDP, Q4_FERTILITY]
    )

    q4_pairs = q4_pairs[
        q4_pairs[Q4_GDP] > 0
    ].copy()

    q4_pairs["log_gdp"] = np.log10(
        q4_pairs[Q4_GDP]
    )

    fitted_samples = []

    annual_rows = []

    fits = {}

    # ------------------------------------------------------------------
    # Build annual regressions
    # ------------------------------------------------------------------

    for year, sample in q4_pairs.groupby("Year"):

        x = sample["log_gdp"]

        y = sample[Q4_FERTILITY]

        if len(sample) < 3:
            continue

        if x.nunique() < 2:
            continue

        r = x.corr(y)

        slope, intercept = np.polyfit(
            x,
            y,
            1,
        )

        sample = sample.copy()

        sample["Fitted"] = slope * x + intercept

        sample["Residual"] = (
            y - sample["Fitted"]
        )

        fitted_samples.append(sample)

        fits[year] = (
            slope,
            intercept,
        )

        annual_rows.append(
            {
                "Year": year,
                "Correlation": r,
                "Complete pairs": len(sample),
                "Total economies": q4_totals.loc[year],
            }
        )

    if not annual_rows:
        raise ValueError(
            "Q4: No usable annual observations."
        )

    annual = (
        pd.DataFrame(annual_rows)
        .set_index("Year")
    )

    residuals = pd.concat(
        fitted_samples,
        ignore_index=True
    )

    years = list(
        range(
            int(annual.index.min()),
            int(annual.index.max()) + 1,
        )
    )

    return {
        "annual": annual,
        "residuals": residuals,
        "fits": fits,
        "years": years,
        "pairs": q4_pairs,
        "data": q4_data,
    }


# ============================================================================
# 3. SCATTERPLOT
#
# Interactive:
#     controlled by Shiny year slider
# ============================================================================

def create_q4_scatter(
    prepared,
    year,
):

    annual = prepared["annual"]

    residuals = prepared["residuals"]

    fits = prepared["fits"]

    pairs = prepared["pairs"]

    sample = residuals[
        residuals["Year"] == year
    ]

    fig = px.scatter(
        sample,
        x=Q4_GDP,
        y=Q4_FERTILITY,
        color="region",
        color_discrete_map=Q4_COLORS,
        hover_name=Q4_COUNTRY,
        hover_data={
            "income": True,
            "Fitted": ":.1f",
            "Residual": ":+.1f",
        },
    )

    if year in fits and len(sample) > 0:

        slope, intercept = fits[year]

        log_x = np.linspace(
            sample["log_gdp"].min(),
            sample["log_gdp"].max(),
            50,
        )

        fig.add_scatter(
            x=10 ** log_x,
            y=slope * log_x + intercept,
            mode="lines",
            name="Annual Fit",
            line=dict(
                color="gray",
                dash="dash",
            ),
        )

        summary = annual.loc[year]

        r = summary["Correlation"]

        title = (
            f"{year} | Pearson r = {r:+.2f} | "
            f"{summary['Complete pairs']:.0f}/"
            f"{summary['Total economies']:.0f} economies"
        )

    else:

        title = (
            f"{year} | Insufficient data"
        )

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=500,
    )

    fig.update_xaxes(
        title="GDP per Capita (2010 USD)",
        type="log",
        range=[
            pairs["log_gdp"].min() - 0.08,
            pairs["log_gdp"].max() + 0.08,
        ],
    )

    fig.update_yaxes(
        title="Births per 1,000 Women Ages 15-19",
        range=[
            0,
            pairs[Q4_FERTILITY].max() * 1.08,
        ],
    )

    return fig


# ============================================================================
# 4. CORRELATION-OVER-TIME (static scatter with hover tooltips)
# ============================================================================

def create_q4_correlation_plot(
    prepared,
):

    annual = prepared["annual"]

    years = prepared["years"]

    fig = px.line(
        annual
        .reindex(years)
        .rename_axis("Year")
        .reset_index(),
        x="Year",
        y="Correlation",
        markers=True,
        hover_data={
            "Correlation": ":+.2f",
            "Complete pairs": ":.0f",
            "Total economies": ":.0f",
        },
        template="plotly_white",
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray",
    )

    fig.update_yaxes(
        range=[-1.05, 1.05]
    )

    fig.update_layout(
        height=350,
        title="Correlation Over Time",
    )

    return fig


# ============================================================================
# 5. RESIDUAL HEATMAP (static with hover interactivity)
# ============================================================================

def create_q4_heatmap(
    prepared,
):

    residuals = prepared["residuals"]

    q4_data = prepared["data"]

    years = prepared["years"]

    grid = residuals.pivot(
        index=Q4_COUNTRY,
        columns="Year",
        values="Residual",
    )

    grid = grid.reindex(
        index=sorted(
            q4_data[
                Q4_COUNTRY
            ].unique()
        ),
        columns=years,
    )

    bound = max(
        float(
            grid.abs().max().max()
        ),
        0.01,
    )

    fig = go.Figure(
        go.Heatmap(
            x=list(grid.columns),
            y=list(grid.index),
            z=(
                grid
                .astype(object)
                .where(grid.notna(), None)
                .values
                .tolist()
            ),
            zmin=-bound,
            zmax=bound,
            colorscale=[
                [0, "#2166AC"],
                [0.5, "#F7F7F7"],
                [1, "#B35806"],
            ],
            hoverongaps=False,
            colorbar=dict(
                title="Residual"
            ),
        )
    )

    fig.update_layout(
        template="plotly_white",
        height=500,
        title=(
            "Observed Fertility "
            "Minus Predicted Fertility"
        ),
    )

    fig.update_yaxes(
        autorange="reversed"
    )

    return fig