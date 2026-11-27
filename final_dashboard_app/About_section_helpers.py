import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


# ============================================================
# CHART 1: Coverage / Data Completeness
# ============================================================
def create_coverage_plot(df):
    columns = {
        "gdp_per_capita_const2010usd": "Economy",
        "gdp_per_capita_PPP": "Economy",

        "sanitation_basic_pct": "Environment",
        "water_basic_pct": "Environment",
        "open_defecation_pct": "Environment",

        "life_expectancy": "Health",
        "infant_mortality": "Health",
        "under5_mortality": "Health",

        "primary_enrollment": "Education",
        "secondary_enrollment": "Education",
        "literacy_rate": "Education",

        "adolescent_fertility_per_1000_women": "Gender"
    }

    color_map = {
        "Economy": "#0072B2",      # blue
        "Environment": "#009E73", # bluish green
        "Health": "#D55E00",      # vermillion
        "Education": "#CC79A7",   # reddish purple
        "Gender": "#E69F00"       # orange
    }

    rows = []

    for col, group in columns.items():

        if col not in df.columns:
            continue

        coverage = (
            df[col]
            .notna()
            .mean()
            * 100
        )

        rows.append(
            {
                "column": col,
                "coverage": coverage,
                "group": group
            }
        )

    summary = pd.DataFrame(rows)

    summary = summary.sort_values(
        "coverage",
        ascending=False
    )

    fig, ax = plt.subplots(
        figsize=(12, 6)
    )

    colors = [
        color_map[g]
        for g in summary["group"]
    ]

    ax.bar(
        summary["column"],
        summary["coverage"],
        color=colors
    )

    ax.set_ylabel(
        "% Non-Null Values"
    )

    ax.set_title(
        "Data Coverage by Variable (% Non-Null Observations for (country, year))"
    )

    ax.tick_params(
        axis="x",
        rotation=45
    )
    for label in ax.get_xticklabels():
        label.set_horizontalalignment("right")

    # Create table-name legend (edu, env, health, gender, etc.)
    legend_handles = [
        Patch(
            color=color,
            label=group
        )
        for group, color in color_map.items()
    ]
    ax.legend(
        handles=legend_handles,
        title="Variable Category",
        loc="upper right"
    )

    # add grid lines for y-axis (% coverage) for readability
    ax.grid(
        axis="y",
        color="black",
        linestyle="--",
        linewidth=0.8,
        alpha=0.3
    )
    ax.set_axisbelow(True)

    # return fig to be rendered
    plt.tight_layout()

    return fig



# ============================================================
# CHART 2: Overall Regional Trends (Econ., Edu., Health)
#   (GDP per capita, secondary enrollment, life exp. over time)
#   arranged in a 1x3 subplot figure (side-by-side)
# ============================================================
def create_overview_trends_plot(df, group_by_attr, group_by_attr_list):

    trend_df = (
        df.groupby(
            ["Year", group_by_attr]
        )
        [
            [
                "gdp_per_capita_const2010usd",
                "secondary_enrollment",
                "life_expectancy"
            ]
        ]
        .mean()
        .reset_index()
    )

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(16, 5)
    )

    metrics = [
        (
            "gdp_per_capita_const2010usd",
            "GDP per Capita (log-scale; avg.)"    # label
        ),
        (
            "secondary_enrollment",
            "Secondary Enrollment (avg.)"          # label
        ),
        (
            "life_expectancy",
            "Life Expectancy (avg.)"    # label
        )
    ]

    for ax, (col, title) in zip(
        axes,
        metrics
    ):

        for region in group_by_attr_list:

            data = trend_df[
                trend_df[group_by_attr] == region
            ]

            ax.plot(
                data["Year"],
                data[col],
                label=region
            )

        ax.set_title(title)
        ax.set_xlabel("Year")
        ax.legend()
        

    # axes[0].legend()

    # make the GDP (object 0 in the axes object) log-scale
    axes[0].set_yscale("log")

    plt.tight_layout()

    return fig



# ============================================================
# CHART 3: Static Preview of Interactive Scatterplots
# ============================================================
def create_example_scatter_plot(df):

    plot_df = df[
        df["Year"] == 2002
    ].copy()

    fig, ax = plt.subplots(
        figsize=(8, 6)
    )

    colors = {
        "East Asia": "#1f77b4",
        "Southeast Asia": "#ff7f0e"
    }

    for region in colors:

        temp = plot_df[
            plot_df["region"] == region
        ]

        ax.scatter(
            temp["secondary_enrollment"],
            temp["life_expectancy"],
            label=region,
            color=colors[region],
            alpha=0.8
        )

    ax.set_xlabel(
        "Secondary Enrollment (%)"
    )

    ax.set_ylabel(
        "Life Expectancy"
    )

    ax.set_title(
        "Education vs Life Expectancy (2019)"
    )

    ax.legend()

    plt.tight_layout()

    return fig


