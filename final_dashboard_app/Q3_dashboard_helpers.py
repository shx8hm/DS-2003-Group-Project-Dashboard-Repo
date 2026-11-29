# ============================================================================
# SECTION 0. IMPORT statements
# ============================================================================

# --- Libraries ---
import ipywidgets as widgets
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px 
import seaborn as sns                  
from matplotlib.patches import Patch    






# ============================================================================
# PART 1: CONSTANTS for Q3's Render Logic
# ============================================================================

# 1.0. Aesthetic details
sns.set_theme(style="whitegrid")
plt.rcParams.update({"font.sans-serif": "Arial", "font.family": "sans-serif"})


# 1.1. Numeric Constants
START_YEAR = 2000 #no sanitation data before 2000
END_YEAR = 2019
CEILING = 95.0
ANOMALY_Z = 1.5 #deviation to determine if a country is an anomaly or not


# 1.2. specfic theme colors to be changed across all graphs
region_colors = {"East Asia": "#7B2CBF", "Southeast Asia": "#F77F00"}


# 1.3. labels for all the following visualiations for easy reference
x_names = {
    "sanitation_basic_pct": "Basic sanitation",
    "water_basic_pct": "Basic drinking water",
}
y_names = {
    "life_expectancy": "Life expectancy",
    "infant_mortality": "Infant mortality",
    "under5_mortality": "Under-5 mortality",
}
y_increase_labels = {
    "life_expectancy": "Life expectancy increase (years)",
    "infant_mortality": "Infant mortality drop (deaths per 1,000 births)",
    "under5_mortality": "Under-5 mortality drop (deaths per 1,000 births)",
}
y_units = {
    "life_expectancy": "years",
    "infant_mortality": "fewer deaths per 1,000",
    "under5_mortality": "fewer deaths per 1,000",
}

# 1.4. some columns have lower changes as better like infant mortalitly while higher is better for life expectency
higher_is_better = {
    "life_expectancy": True,
    "infant_mortality": False,
    "under5_mortality": False,
}


# 1.5. read in the data and copy it into a dataframe
"""NOTE: 11/28 PM relocated - read CSV + filter data is now done ONCE, in app.py (globally at startup) """
# df = pd.read_csv("asia_health_sanitation.csv")    # old address (pre-integration-test 11/27)
# df = pd.read_csv("../data/clean/panel_1980_2010.csv")


# NOTE: (11/27 PM - RELOCATED - read CSV + filter data IS NOW DONE once in app.py (once globally at startup))
"""
df_filtered = df[df["Year"].between(START_YEAR, END_YEAR)].copy()
print(f"Loaded {len(df_filtered)} rows covering {START_YEAR} to {END_YEAR}.")
print("Regions:", list(df_filtered["region"].unique()))
"""





# Q3 df Filter function (difference between Q2 - 'filter' means, ALL 300 records pertaining to 2000-2019 (when sanitation data is available))
def filter_data_q3_range(df):
    df_filtered = df[df["Year"].between(START_YEAR, END_YEAR)].copy()
    return df_filtered







# ============================================================================
# PART 2: Helper Functions for Q3 Rendering
# ============================================================================

# 2.1. get_changes() - dynamic update function for when data-filtering UI is changed
def get_changes(data, y_col="life_expectancy", x_col="sanitation_basic_pct"):
    #if there is an empty column for the given year, just drop the row
    valid = data.dropna(subset=[x_col, y_col]).sort_values("Year")


    # aggregate the data based on its year from the start year to the end year
    agg_data = valid.groupby("Country Name").agg(
        region=("region", "first"),
        start_year=("Year", "first"),
        end_year=("Year", "last"),
        x_start=(x_col, "first"),
        x_end=(x_col, "last"),
        y_start=(y_col, "first"),
        y_end=(y_col, "last"),
    )


    #determine total change from start year to end year
    agg_data["x_change"] = agg_data["x_end"] - agg_data["x_start"]
    agg_data["y_change"] = agg_data["y_end"] - agg_data["y_start"]


    #since there is a mix of higher percent being better, negate the percentange if higher isn't better to reflect a positive change
    agg_data["y_improvement"] = agg_data["y_change"] if higher_is_better[y_col] else -agg_data["y_change"]


    #drop any country where it only has a single year of data
    agg_data = agg_data[agg_data["end_year"] > agg_data["start_year"]]

    return agg_data.reset_index()


# 2.2. high_initial_health() - conditional labelling of countries with high starting health (i.e., Japan, Hong Kong SAR, Singapore)
def high_inital_health(changes):
    """Country names for chart labels, with a * if they started at the ceiling."""
    # Remove commas (e.g. "Korea, Rep." -> "Korea Rep.") so names are cleaner on charts
    names = changes["Country Name"].str.replace(",", "", regex=False)

    # Add a * to countries that already had 95%+ access in their first year
    stars = np.where(changes["x_start"] >= CEILING, "*", "")

    return names + stars








# ============================================================================
# PART 3: Function for rendering correlation matrix
# 
#   Shows: how strongly increases in sanitation or water access 
#   correspond-to improvements in each health outcome, from 2000-2019. 
# 
#   Each box is one pair of measures, with the number of countries underneath.
# ============================================================================
def q3_create_correlation_matrix(data):
    correlations = pd.DataFrame(index=x_names.values(), columns=y_names.values(), dtype=float)
    box_text = pd.DataFrame(index=x_names.values(), columns=y_names.values(), dtype=object)


    for x_col, x_label in x_names.items():
        for y_col, y_label in y_names.items():
            #get the correlation for each x,y column pair
            changes = get_changes(data, y_col, x_col)
            r = changes["x_change"].corr(changes["y_improvement"])

            #store the results
            correlations.loc[x_label, y_label] = r
            box_text.loc[x_label, y_label] = f"{r:.2f}\n(n={len(changes)})"


    fig, ax = plt.subplots(
        figsize=(9, 4)
    )

    sns.heatmap(
        correlations,
        ax=ax,
        annot=box_text,
        fmt="",
        cmap="RdBu",
        vmin=-1,
        vmax=1,
        linewidths=2,
        linecolor="white",
        cbar_kws={"label": "Correlation of Data Columns"},
        annot_kws={"size": 12, "weight": "bold"},
    )

    ax.set_title(f"Do bigger access gains go with bigger health improvements?\nCorrelation of changes, {START_YEAR}-{END_YEAR}, by country\n(Note: 'improvement' means increase in life-exp; decrease for mortality)", fontsize=12, weight="bold", pad=12)
    
    ax.tick_params(
        axis="y",
        rotation=0,
    ) #makes the names easier to read
    
    fig.tight_layout()
    return fig      # NOTE: Quarto expects a fig object that it'll render at runtime






# ============================================================================
# PART 4: Viz #2 (Interactive Scatterplot)
# See the [sanitation]/[health] corr. for countries in an individual year
# ============================================================================
def create_single_year_scatter(df_filtered, axis_ranges, year=2000, x_var="sanitation_basic_pct", y_var="life_expectancy"):
    #only use years in the slider
    year_data = df_filtered[df_filtered["Year"] == year]

    #scatter plot with variable controls
    fig = px.scatter(
        year_data,
        x=x_var,
        y=y_var,
        color="region",
        color_discrete_map=region_colors,
        hover_name="Country Name",
        hover_data=["income"],
    )
    #variable title


    r = 0.0
    cur_data = year_data[[x_var, y_var]].dropna() #get all of the current data for the year with the x, y columns
    if len(cur_data) >= 3 and cur_data[x_var].nunique() > 1: #only do correlation if at least 3 countries have data for the year
       
        
        #get correlation line information, and the min_max values for the graph
        slope, intercept = np.polyfit(cur_data[x_var], cur_data[y_var], deg=1)
        r = cur_data[x_var].corr(cur_data[y_var])
        line_x = np.array([cur_data[x_var].min(), cur_data[x_var].max()])

        #add the line to the graph
        fig.add_scatter(
            x=line_x,
            y=slope * line_x + intercept,
            mode="lines",
            name="Overall trend",
            line=dict(color="gray", dash="dash", width=2),
        )

    title = f"{x_names[x_var]} vs {y_names[y_var].lower()} ({year}) | r = {r:.2f}, # of Countries = {len(cur_data)}"
    
    # Fix axes to a reasonable range, so that points move
    xmin, xmax = axis_ranges[x_var]
    ymin, ymax = axis_ranges[y_var]
    padding_x = (xmax - xmin) * 0.05  # add 5% padding
    fig.update_xaxes(
        range=[xmin - padding_x, xmax + padding_x],
    )

    padding_y = (ymax - ymin) * 0.05
    fig.update_yaxes(
        range=[ymin - padding_y, ymax + padding_y]
    )
    
    fig.update_layout(
        title=title,
        xaxis_title=x_names[x_var],
        yaxis_title=y_names[y_var],
        # xaxis_range=axis_ranges[x_var], #keep the axis range same across the graphs when variables change
        # yaxis_range=axis_ranges[y_var],
    )




    return fig      # NOTE: Quarto expects a fig object that it'll render at runtime






# ============================================================================
# PART 5: (Viz #3) - Interactive horizontal barplot
#   shows acutal versus (-) expected change in [health metric] given [sanitation]
# ============================================================================
def create_anomaly_plot(df_filtered, y_col="life_expectancy", x_col="sanitation_basic_pct"):
    #gets the change from start to end of the data
    changes = get_changes(df_filtered, y_col, x_col)


    # take the correlation line and use it for expected value 
    if len(changes) < 3 or changes["x_change"].nunique() < 2:
        print("Not enough countries with data (or no variation) for this pair.")
        return
    slope, intercept = np.polyfit(changes["x_change"], changes["y_improvement"], deg=1)
    expected = slope * changes["x_change"] + intercept

    #create a new column to store the difference between expected and actual improvement, then use the z-score to determine cutoff for anamoly
    changes["difference"] = changes["y_improvement"] - expected
    cutoff = ANOMALY_Z * changes["difference"].std()


    #label countries that already had high-inital health and sort difference from most to least
    changes["label"] = high_inital_health(changes)
    changes = changes.sort_values("difference").reset_index(drop=True)


    #color selection for the bar based on if it beat or lost to expectations
    colors = np.select(
        [changes["difference"] >= cutoff, changes["difference"] <= -cutoff],
        ["green", "red"],
        default="gray",
    )



    fig, ax = plt.subplots(
        figsize=(10, 0.45 * len(changes) + 2.5)
    ) #adjust to the number of countries
    ax.barh(changes["label"], changes["difference"], color=colors) # make the horizontal bar plot

    #show the cutoffs for anamoly or not
    ax.axvline(0, color="black", linewidth=1)
    ax.axvline(cutoff, color="gray", linestyle="--", linewidth=1)
    ax.axvline(-cutoff, color="gray", linestyle="--", linewidth=1)



    ax.set_xlabel(f"Actual minus expected: {y_increase_labels[y_col].lower()}", weight="bold")
    title = f"Which countries broke the pattern? ({START_YEAR}-{END_YEAR})"
    title += f"\nTypical pattern: +10 %-points of {x_names[x_col].lower()} access = {slope * 10:+.2f} {y_units[y_col]}"
    ax.set_title(title)
    ax.legend(
        handles=[
            Patch(color="green", label="Health improved MORE than expected"),
            Patch(color="red", label="Health improved LESS than expected"),
        ],
        loc="upper left", fontsize=9,
    )
    plt.tight_layout()


    #print the info of the countries that were flagged
    """
    flagged = changes[changes["difference"].abs() >= cutoff]
    print("Flagged countries (gap from expected):")
    for _, row in flagged.iterrows():
        diff_info = f"{row['label']}\t{row['difference']:+.2f}"
        health_info = f"(sanitation +{row['x_change']:.1f} pts, health {row['y_improvement']:+.2f})"
        info = diff_info + health_info
        print(info)
    """


    return fig




# Get flagged countries
#   (text to display at bottom of the anomaly plot (which countries improved more/less in [health metric - y], given improvement 2000-2019 in [sanitation metric - x]))
def get_flagged_countries_text(df_filtered, y_col="life_expectancy", x_col="sanitation_basic_pct"):
    # 1. gets the change from start to end of the data
    changes = get_changes(df_filtered, y_col, x_col)

    # 2. take the correlation line and use it for expected value 
    if len(changes) < 3 or changes["x_change"].nunique() < 2:
        print("Not enough countries with data (or no variation) for this pair.")
        return
    slope, intercept = np.polyfit(changes["x_change"], changes["y_improvement"], deg=1)
    expected = slope * changes["x_change"] + intercept

    # 3. create a new column to store the difference between expected and actual improvement, then use the z-score to determine cutoff for anamoly
    changes["difference"] = changes["y_improvement"] - expected
    cutoff = ANOMALY_Z * changes["difference"].std()

    # 4. label countries that already had high-inital health and sort difference from most to least
    changes["label"] = high_inital_health(changes)
    changes = changes.sort_values("difference").reset_index(drop=True)

    # 5. print the info of the countries that were flagged
    flagged = changes[changes["difference"].abs() >= cutoff]
    info = "Flagged countries (gap from expected):\n"
    for _, row in flagged.iterrows():
        diff_info = f"{row['label']}\t{row['difference']:+.2f}"
        health_info = f"(sanitation +{row['x_change']:.1f} pts, health {row['y_improvement']:+.2f})"
        curr_info = diff_info + health_info

        # NOTE: Integration change - append per-flagged-item output
        #   onto a global (returned) var (info)  
        info = info + curr_info + "\n"

    return info
    








