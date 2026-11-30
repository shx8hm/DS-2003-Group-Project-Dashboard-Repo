# TODO: Add any imports needed here

from shiny import (
    App,
    ui,
    reactive,
    render
)

from shinywidgets import (
    render_plotly,
    output_widget
)

import plotly
from htmltools import HTMLDependency




# ============================================================================
# PART 1: GLOBAL STATE (data and helper-functions: for each section/question)
#   1. Read data
#   2. For each question - Import helper functions,  compute axis ranges (of individual attributes)
# ============================================================================


import pandas as pd
# A. Global state: read data (shared across all sections) ONCE, at the beginning.  
df = pd.read_csv(
    "data/panel_1980_2010.csv"
)



# B. Setup each question's state, as necessary
#   (e.g., helper functions, column ranges, etc.)

"""
ABOUT SECTION - Setup
"""
from About_section_helpers import (
    create_coverage_plot,
    create_overview_trends_plot,
    create_example_scatter_plot
)




"""
Q1 State SETUP
"""

from Q1_dashboard_helpers import (
    prepare_q1_data,
    fig_dumbbell,
    fig_trajectories,
    get_cluster_summary_text,
    HEALTH,
)

Q1_state = prepare_q1_data(df)




"""
Q2 State SETUP
"""
# Q2 state: Import helper functions
from Q2_dashboard_helpers import (
    education_vars,
    health_vars,
    filter_data,
    compute_axis_ranges,
    create_scatterplot,
    filter_data_q2_range,
    q2_create_correlation_matrix,
)

# Q2 states:  Compute ranges for each variable (keep plotting consistent)
Q2_axis_ranges = compute_axis_ranges(
    df=df,
    x_vars=education_vars,
    y_vars=health_vars
)



"""
Q3 State SETUP
"""
from Q3_dashboard_helpers import (
    x_names,
    y_names,
    filter_data_q3_range,
    q3_create_correlation_matrix,
    create_single_year_scatter,
    create_anomaly_plot,
    get_flagged_countries_text,
    ANOMALY_Z,
)
Q3_axis_ranges = compute_axis_ranges(
    df=df,
    x_vars=list(x_names.keys()),
    y_vars=list(y_names.keys()),
)

# Note: axis_ranges is computed in the same way for Q2 and Q3



"""
Q4 State SETUP
"""

from Q4_dashboard_helpers import (
    prepare_q4_data,
    create_q4_scatter,
    create_q4_correlation_plot,
    create_q4_heatmap,
)

# Precompute all Q4 state once
Q4_state = prepare_q4_data(df)







# ============================================================================
# PART 2: Dashboard Structure (tabbed between: About, Q1, Q2, Q3, Q4)
# ============================================================================

# Load plotly.js once in <head> from the copy bundled with plotly.py.
# The animated Q1 chart is rendered via fig.to_html(include_plotlyjs=False),
# and its inline Plotly.newPlot script needs a global Plotly at insertion time.
# (include_plotlyjs="cdn" cannot work there: jQuery loads cross-domain scripts
# asynchronously, so the inline script runs before the CDN finishes loading.)
plotly_js_dep = HTMLDependency(
    "plotly",
    plotly.__version__,
    source={"package": "plotly", "subdir": "package_data"},
    script={"src": "plotly.min.js"},
)

app_ui = ui.page_navbar(

    plotly_js_dep,

    # ============================================================
    # ABOUT TAB (dataset overview, project goals, static insights)
    # ============================================================

    ui.nav_panel(

        "About",

        ui.h2(
            "Development in East and Southeast Asia (1980–2019)"
        ),

        ui.p(
            """
            This dashboard explores the relationships between education,
            sanitation, economic development, and public-health outcomes
            across East and Southeast Asia between 1980 and 2019.
            """
        ),

        # ============================================================
        # DATASET DESCRIPTION
        # ============================================================

        ui.card(

            ui.card_header(
                "Dataset Description"
            ),

            ui.p(
                """
                We use the World Bank Data by Indicators (1960–2020)
                dataset describing economic, environmental, educational,
                demographic, and health outcomes across countries over time.
                """
            ),

            ui.markdown(
                """
                *Note: We sourced the raw data from the class-provided GitHub repo ('World-Bank-Data-by-Indicators'; https://github.com/light-and-salt/World-Bank-Data-by-Indicators/tree/master)*
                """
            ),

            ui.p(
                """
                For this project, relevant indicators were extracted,
                cleaned, and merged into a single long-format dataframe
                containing one row per country per year and one column
                for each selected indicator.
                """
            ),

            ui.p(
                """
                The original source data stored each indicator separately
                in wide format. Countries and indicators of interest were
                filtered, joined together, and transformed into an analysis-
                ready structure.
                """
            )
        ),

        # ============================================================
        # VARIABLES USED
        # ============================================================

        ui.card(

            ui.card_header(
                "Variables Used"
            ),

            ui.markdown(
                """
                **Economy**
                - GDP per capita (constant 2010 USD)
                - GDP per capita PPP (constant 2010 USD)

                **Environment**
                - Basic sanitation access (%)
                - Drinking water access (%)
                - Open defecation (%)

                **Health**
                - Infant mortality rate (per 1000 births)
                - Under-5 mortality rate (per 1000 births)
                - Life expectancy (years)

                **Education**
                - Primary enrollment (%)
                - Secondary enrollment (%)
                - Literacy rate (%)

                **Gender**
                - Adolescent fertility rate (per 1000 women age 15-19)
                """
            )
        ),

        # ============================================================
        # PROJECT GOALS
        # ============================================================

        ui.card(

            ui.card_header(
                "Project Goals"
            ),

            ui.p(
                """
                Our objective is to investigate how different dimensions
                of human development influence public-health outcomes
                across East and Southeast Asia.
                """
            ),

            ui.p(
                """
                Users can explore how factors such as educational access,
                sanitation infrastructure, and economic development relate
                to health indicators such as mortality and life expectancy.
                """
            )
        ),

        # ============================================================
        # RESEARCH QUESTIONS
        # ============================================================

        ui.card(

            ui.card_header(
                "Research Questions"
            ),

            ui.markdown(
                """
                **Q1**
                - How have economic development and public-health outcomes
                changed across countries in East and Southeast Asia?

                **Q2**
                - To what extent is educational access associated with
                improved health outcomes?

                **Q3**
                - To what extent is sanitation access associated with
                improved health outcomes?

                **Q4**
                - How is adolescent fertility associated with economic
                prosperity across countries and over time?
                """
            )
        ),

        # ============================================================
        # 1. DATA COVERAGE CHART
        # ============================================================

        ui.card(

            ui.card_header(
                "Dataset Coverage and Quality"
            ),

            ui.p(
                """
                Caption: coverage chart showing the percentage of
                non-null observations available for each variable. 
                Bars are colored by source category
                (economy, environment, health, education, gender).
                """
            ),

            ui.markdown(
                """
                **Variables with good coverage (70+%) across 1980-2020:**
                - Health: Life Expectancy, Infant / Under-5 Mortality
                - Economy: GDP-per-capita, GDP-per-capita-PPP, primary enrollment %
                - Gender: Adolescent fertility rate
                
                **Variables with good coverage 2000-2020 (World Bank started collecting this data later):**
                - Health: water_basic_pct, sanitation_basic_pct, open_defecation_pct

                **Variables with limited coverage 1980-2020:**
                - Education: secondary_enrollment (~60%), literacy_rate (many gaps)
                """
            ),

            ui.output_plot(
                "intro_coverage_plot", 
                height="700px",
                width="1000px",
            )
        ),

        # ============================================================
        # KEY FINDINGS
        # ============================================================

        ui.card(

            ui.card_header(
                "Key Findings"
            ),

            ui.markdown(
                """
                **Variation Across Countries**

                - East and Southeast Asia provide substantial variation in
                development levels, ranging from lower-middle-income to
                high-income economies.

                **Rapid Development Over Time**

                - Many countries experienced substantial improvement in
                economic output, educational attainment, and public-health
                outcomes during the study period.

                - This reflects historical context: in this time period, 
                many developing (lower/middle) income countries in this region 
                experienced significant economic reform, 
                even amidst complex factors and periodic instability. 

                - Example (high): Singapore and South Korea progressed towards high-income economy status in the 1980s and 1990s, corresponding to a shift towards a knowledge-based economy and high tech. 
                - Example (middle): Since the 1990s, China, Vietnam, Thailand, Indonesia, and Malaysia started implementing sweeping economic reforms, improving infrastructure, and attracting foreign investment
                - Example (low): Sinec the 2000s, less-developed countries in this region made significant improvements in basic sanitation and education, even as economic growth was staggered by chronic instability (i.e., in Cambodia and Myanmar). 

                **Strong Covariation**

                Preliminary analysis suggests meaningful correlations 
                between improvements in education, sanitation, and broader
                health outcomes.
                """
            )
        ),

        # ============================================================
        # 2. TRENDS OVERVIEWS
        # ============================================================

        ui.card(

            ui.card_header(
                "Regional Development Trends (by region)"
            ),

            ui.p(
                """
                Static line charts showing change of
                GDP per capita, educational attainment, and sanitation
                access over time, averaged across region or income-level. 
                """
            ),

            ui.markdown(
                """
                *Note: 2020 data is largely missing from our data source, hence the downward trend in the GDP-per-capita plot*
                
                **Key takeaways (by region):**
                - On average, across the timeframe, both regions showed significant economic growth, educational attainment, and sanitation, as measured by these metrics. 
                - East Asia (on the average) showed a higher magnitude of economic growth across this period
                -- *This may be explained by the already-developed economy of Japan, followed by the rapid growth of South Korea and China since 1980 into major powerhouses for manufacturing, R+D, and IT industries.* 
                """
            ),

            ui.output_plot(
                "intro_overview_plot_by_region", 
                height="500px"
            ),

            ui.output_plot(
                "intro_overview_plot_by_income",
                height="500px"
            )
        ),

        # ============================================================
        # 3. EXAMPLE SCATTER
        # ============================================================

        ui.card(

            ui.card_header(
                "Example Relationship"
            ),

            ui.p(
                """
                Static snapshot of the Q2 education-versus-
                health relationship for a representative year.
                """
            ),

            ui.output_plot(
                "intro_example_scatter",
                height="500px",
                width="700px"
            )
        )
    ),

    # ============================================================
    # Q1's Tab
    # ============================================================

    ui.nav_panel(

        "Q1 - Development Patterns",    # page title (nav_panel)


        # ============================================================
        # Q1 Visual 0:
        # Static GDP-per-capita improvement ranking
        #
        # Purpose:
        #   Provide economic-development context before users
        #   investigate health-outcome improvements.
        #
        # Note:
        #   Uses the same start/end years chosen in the sidebar,
        #   but is always GDP.
        # ============================================================
        ui.card(
            ui.card_header(
                "Visualization 0: GDP per Capita Growth"
            ),

            ui.markdown(
                """
                Compare GDP per capita growth between the selected
                start and end years.

                Hollow circles show the start-year value.
                Filled circles show the end-year value.

                Countries are ranked by absolute GDP-per-capita gain.
                """
            ),

            ui.div(
                output_widget(
                    "q1_gdp_dumbbell"
                ),
                style="max-width:1200px;",
            ),
        ),

        ui.layout_sidebar(

            ui.sidebar(

                ui.input_select(
                    "q1_health",
                    "Health Indicator",
                    choices={
                        "life_exp":
                            "Life Expectancy",

                        "infant_mort":
                            "Infant Mortality",

                        "u5_mort":
                            "Under-5 Mortality",
                    },
                    selected="life_exp",
                ),

                ui.input_slider(
                    "q1_start",
                    "Start Year",
                    min=1980,
                    max=2010,
                    value=1980,
                ),

                ui.input_slider(
                    "q1_end",
                    "End Year",
                    min=1980,
                    max=2019,
                    value=2019,
                ),

                ui.input_numeric(
                    "q1_clusters",
                    "Number of Clusters",
                    value=3,
                    min=2,
                    max=5,
                ),
            ),

            ui.card(

                ui.card_header(
                    "Visualization 1: Ranked Development Gains"
                ),

                ui.div(
                    output_widget(
                        "q1_dumbbell"
                    ),
                    style="max-width:1200px;",
                ),
            ),

            ui.card(

                ui.card_header(
                    "Visualization 2: GDP vs Health Trajectories"
                ),

                ui.div(
                    #output_widget(
                    #    "q1_trajectory"
                    #),
                    ui.output_ui(
                        "q1_trajectory"
                    ),
                    style="max-width:1200px;",
                ),
            ),

            ui.card(

                ui.card_header(
                    "Visualization 3: Cluster Summary"
                ),

                ui.output_text_verbatim(
                    "q1_cluster_summary"
                ),
            ),
        ),
    ),

    # ============================================================
    # Q2's Tab (Education vs. Health Outcome)
    # ============================================================

    ui.nav_panel(

        "Q2 - Education and Health",

        # 2.1 - Static heatmap (correlation matrix between education/health)
        ui.card(
            ui.card_header(
                ui.markdown(
                    "## Q2: Correlation heatmap (education and health)"
                ),
            ),

            ui.markdown(
                """
                - **Purpose:** This heatmap provides an overview to how-strongly improving educational-access corresponds to improvements in public-health outcomes. 
                - **Shows:** how strongly increases in educational access lines up with improvements in each health outcome, across countries, from 1980-2019. Each box is one pair of measures, with the number of countries underneath.
                - **Conclusion: Strongest Insight:** From 1980-2019, increases in **secondary enrollment** (%) is moderately correlated with improvement in overall life expectancy.
                    - **Notably**, increases in **progression_to_secondary** correspond to decreases in infant and under-5 mortality. 
                    - *Limitation: As noted in the About page's `Coverage` section, `secondary enrollment` had only 60% non-null values across all country-year combinations. Thus, we'd need to find more reliable/complete data to draw stronger conclusions regarding secondary enrollment and health.*
                - **Conclusion: Weaker Insights:** Across this period, primary enrollment improvements had near-zero (<0.1) correlation with health improvements. 
                    - In context, this may be explained by the relatively-high primary enrollment rates East and Southeast Asia had (verified externally) from 1980.
                    - In other words, since overall primary enrollment started-out pretty high, there wasn't much improvement room to be measured.  
                """
            ),

            ui.div(
                ui.output_plot("q2_correlation_matrix"),
                style="max-width:850px; "
            )
        ),

        ui.layout_sidebar(

            ui.sidebar(

                ui.input_slider(
                    "year",
                    "Year",
                    min=1980,
                    max=2019,
                    value=2000
                ),

                ui.input_select(
                    "x_var",
                    "Education Metric (x)",
                    choices=education_vars,
                    selected="secondary_enrollment"
                ),

                ui.input_select(
                    "y_var",
                    "Health Outcome (y)",
                    choices=health_vars,
                    selected="under5_mortality"
                ),

                ui.input_checkbox_group(
                    "regions",
                    "Region",
                    choices=[
                        "East Asia",
                        "Southeast Asia"
                    ],
                    selected=[
                        "East Asia",
                        "Southeast Asia"
                    ]
                ),

                ui.input_radio_buttons(
                    "color_var",
                    "Color Encoding",
                    choices=[
                        "region",
                        "income"
                    ],
                    selected="region"
                )
            ),

            # provide a clean title for Q2's scatterplot
            ui.card(
                ui.card_header(
                    ui.markdown(
                        "### Q2 Interactive Scatter: Education vs Health Outcomes (E / SE Asia)"
                    ),
                ),

                ui.markdown(
                    """
                    - **Overview:** How strongly does access to education correspond to public-health outcomes, across individual years *(1980-2019 in E/SE Asia)*?
                    - **Education metrics:** Adult literacy rate (%), Primary enrollment (%), Secondry enrollment (%)
                    - **Health metrics:** Life expectancy (years), Infant mortality (per 1000 births), Under-5 mortality (per 1000 births)
                    <br><br>
                    - **Key takeaways:** Across the countries and education metrics, **Secondary Enrollment** is most-strongly correlated with higher public-health outcomes. 
                        - *Note: For Q2 (here), we are visualizing info for countries in specific years; a user can slide the 'year' selector to animate changes.*
                        - *We'll explore explicit change-over-time in Q3 (for Sanitation and Health metrics), since they're more directly/practically related.*
                    """
                ),

                ui.div(
                    output_widget("Q2_scatterplot"),
                    style="max-width:1200px; margin:auto;"
                )
            )
        )
    ),



    # ============================================================
    # Q3's Tab (heatmap, single year scatter, horizontal barplot)
    # ============================================================

    ui.nav_panel(
        "Q3 - Sanitation and Health",

        # 3.1 - Static heatmap (correlation matrix between sanitation/health)
        ui.card(
            ui.card_header(
                ui.markdown(
                    "## Q3 Visual 1: Correlation heatmap (Subtask 1)"
                ),
            ),

            ui.markdown(
                """
                - **Purpose:** This heatmap provides an overview to how strongly increases in sanitation variables correspond to improvements in health outcomes. 
                - **Shows:** how strongly increases in sanitation or water access line up with improvements in each health outcome, across countries, from 2000-2019 (data for sanitation is available only after 2000). Each box is one pair of measures, with the number of countries underneath.
                - **Insights:** Infant and Under-5 mortality rates are more-strongly correlated with both types of sanitation improvements. 
                """
            ),

            ui.div(
                ui.output_plot("q3_correlation_matrix"),
                style="max-width:850px; "
            )
        ),

        # Q3 Content (heatmap, single year scatter, horizontal barplot)
        ui.layout_sidebar(
            # 3.1 - Q3 controls in sidebar
            #      (Year selector, sanitation metric, health metric)
            ui.sidebar(
                # Year selector
                ui.input_slider(
                    "q3_scatter_year",
                    "Select Year",
                    min=2000,
                    max=2019,
                    value=2000,     # consistent with create_single_year_scatter's default year=2000 value, in Q3_dashboard_helpers.py
                ),

                # Sanitation metric selector (x)
                ui.input_select(
                    "q3_scatter_x_var",
                    "Sanitation Metric (x)",
                    choices=list(x_names)
                ),

                # Health metric selector (y)
                ui.input_select(
                    "q3_scatter_y_var",
                    "Health Metric (y)",
                    choices=list(y_names)
                )
            ),



            ui.card(
                ui.card_header(
                    ui.markdown(
                        "## Visualization 2: Interactive scatter plot (Subtasks 1 and 2)"
                    ),
                ),

                ui.markdown(
                    """
                    - **What it shows:** every dot is a country, so you can see the actual data behind the correlation. Hover over a dot for more information. Can pick any sanitation/water measure and any health outcome.<br>
                    - **How to spot anomalies:** the dashed line is the normal pattern. Dots far above it improved more than their access gain predicts, and dots far below it improved less
                    """
                ),

                ui.div(
                    output_widget("q3_scatter"),    # output_widget is for dynamic plotly
                    style="max-width:1200px; margin:auto;"
                )
            ),
        ),


        # Q3, Viz #3: 
        #   Anomaly barchart (unusually-high or unusually-low change-over-time; interactive)
        #   User chooses: Sanitation metric (x), Health metric (y)
        ui.layout_sidebar(
            ui.sidebar(
                # Sanitation metric selector (x)
                ui.input_select(
                    "q3_anomaly_x_var",
                    "Sanitation Metric (x)",
                    choices=list(x_names)
                ),

                # Health metric selector (y)
                ui.input_select(
                    "q3_anomaly_y_var",
                    "Health Metric (y)",
                    choices=list(y_names)
                )
            ),

            ui.card(
                ui.card_header(
                    ui.markdown(
                        "## Visualization 3: Interactive Horizontal Bar Plot (Subtask 2)"
                    ),
                ),

                ui.markdown(
                    f"""
                    **Shows:** the dashed trend line in Step 2 (at the last year, in the "change" view) is the typical relationship between sanitation gains and health gains. Here, each country's bar is its **distance from that line**: its actual health improvement minus the improvement its sanitation gain would predict.<br>
                    **Interactivity:** Pick any sanitation/water measure and any health outcome.

                    - Dashed lines mark the cutoff (+/-{ANOMALY_Z} standard deviations) for a change-in-y that is an 'outlier'. 
                    - Countries with a change (in y; health outcome) that deviates more than +/-{ANOMALY_Z} s.d. (from the expected change in health outcome (y) given its change in sanitation (x)) are colored as red/green, and explicitly listed below the chart.
                    - A `*` means the country started with at least 95 percent access (to water/santitation (x)), so it had almost no room to improve. (So `*` means 'doesn't represent a meainingful change from 2000-2019'). 
                    """
                ),
                
                ui.div(
                    ui.output_plot("q3_anomaly_plot"),
                    style="""
                        max-width:930px;
                    """
                )
            ),

            ui.card(
                ui.card_header(
                    ui.markdown(
                        "Q3 V2: Unusually-high 2000-2019 change in [sanitation]"
                    ),
                ),

                ui.div(
                    ui.output_text_verbatim("q3_flagged_countries"),
                    style="max-width:1200px; margin:auto;"
                )
            )
        )
    ),



    # ============================================================
    # Q4's Tab
    # ============================================================

    ui.nav_panel(

        "Q4 - Fertility and GDP",

        ui.layout_sidebar(

            # Sidebar for Viz. Q4.1 (fertility-vs-GDP Scatterplot) 
            ui.sidebar( 

                ui.input_slider(
                    "q4_year",
                    "Year",
                    min=min(Q4_state["years"]),
                    max=max(Q4_state["years"]),
                    value=max(Q4_state["years"]),
                ),
            ),

            # Viz. Q4.1 (interactive fertility-vs-GDP Scatterplot)
            ui.card(

                ui.card_header(
                    "Visualization 1: Fertility vs GDP"
                ),

                ui.markdown(
                    """
                    Select a year and explore the
                    relationship between GDP per capita
                    and adolescent fertility.
                    """
                ),

                ui.div(
                    output_widget(
                        "q4_scatter",
                    ), 
                    style="max-width:1000px; ",
                ),
            ),  # card
        ),  # layout_sidebar

        # Viz. Q4.2. Static linechart (fertility(x)-vs-GDP(y): their Correlation-over-time, by year)
        ui.card(

            ui.card_header(
                "Visualization 2: Correlation Over Time"
            ),

            ui.markdown(
                """
                Pearson correlation between GDP
                per capita (x) and adolescent fertility (y)
                for each year.
                """
            ),

            ui.div(
                output_widget(
                    "q4_correlation",
                ), 
                style="max-width:600px;",
            ),
        ),  # card

        # Viz. 4.3. Residual Heatmap
        ui.card(

            ui.card_header(
                "Visualization 3: Residual Heatmap"
            ),

            ui.markdown(
                """
                Positive values indicate fertility
                higher than predicted by GDP.
                Negative values indicate fertility
                lower than predicted.
                """
            ),

            ui.div(
                output_widget(
                    "q4_heatmap",
                ), 
                style="max-width:1000px;",
            ),
        ),  # card

    ),  # Q4 master nav_panel

    title="Dashboard (E/SE Asia Development; 1980-2019)"
)




# ============================================================================
# PART 3: Dynamic RENDER LOGIC (for Q1, Q2, Q3, and Q4) -
#   Only for pages with interactive visualizations
# ============================================================================
def server(input, output, session):
    """
    Intro Render Logic (static plots)
    """
    @render.plot
    def intro_coverage_plot():
        return create_coverage_plot(df)

    @render.plot
    def intro_overview_plot_by_region():
        return create_overview_trends_plot(
            df, 
            "region",
            ["East Asia", "Southeast Asia"]
        )

    @render.plot
    def intro_overview_plot_by_income():
        return create_overview_trends_plot(
            df, 
            "income",
            ["Lower middle", "Upper middle", "High"]
        )

    @render.plot
    def intro_example_scatter():
        return create_example_scatter_plot(df)



    # ============================================================
    # QUESTION 1 - Dynamic Render Logic
    # ============================================================

    # ============================================================
    # Q1 Visual 0: (method q1_gdp_dumbbell below)
    # Static GDP-per-capita dumbbell chart
    #
    # Uses:
    #   Existing fig_dumbbell() helper
    #
    # Difference:
    #   metric is always GDP (static)
    # ============================================================
    @render_plotly
    def q1_gdp_dumbbell():

        fig = fig_dumbbell(
            Q1_state["data"],
            metric="gdp",
            start=input.q1_start(),
            end=input.q1_end(),
            pct=True,   # GDP multiplier - shows rapid growth more potently (also: log scale for GDP)
        )
        # at render-time, make the static GDP dumbbell (change from 1980-2019) non-zoomable
        fig.update_layout(
            dragmode=False,
        )
        return fig  # to be rendered

    @render_plotly
    def q1_dumbbell():

        fig = fig_dumbbell(
            Q1_state["data"],
            metric=input.q1_health(),
            start=input.q1_start(),
            end=input.q1_end(),
        )
        # at render-time, make the dynamic Health Outcome dumbbell (change from 1980-2019) non-zoomable
        fig.update_layout(
            dragmode=False,
        )
        return fig


    @reactive.calc
    def q1_cluster_data():

        fig, cluster_df = fig_trajectories(
            Q1_state["data"],
            health=input.q1_health(),
            start=input.q1_start(),
            end=input.q1_end(),
            color_by="cluster",
            k=input.q1_clusters(),
        )

        return (
            fig,
            cluster_df,
        )

    @render.ui
    def q1_trajectory():
        fig, _ = q1_cluster_data()
        return ui.HTML(
            fig.to_html(
                include_plotlyjs=False,     # plotly.js is loaded once via plotly_js_dep
                full_html=False,
                auto_play=False,
                div_id="q1_trajectory_plot",
                config={"responsive": True, "displaylogo": False},
            )
        )

    """
    @render_plotly      # BUG - the render_plotly through shiny is preventing the slider from animating properly.
    def q1_trajectory():

        fig, _ = q1_cluster_data()

        # DEBUGGING below
        print(
            "Q1 animation diagnostics:",
            len(fig.frames),
            "frames"
        )
        if fig.frames:
            print(
                "First frame name:",
                fig.frames[0].name
            )

        # Insight - python plotly serialisation (i.e., in Q1_dashboard_helpers.py's fig_trajectories()) is fine
        d = fig.to_dict()
        print(
            "frames key exists:",
            "frames" in d
        )
        if "frames" in d:
            print(
                "serialized frame count:",
                len(d["frames"])
            )
        # DEBUGGING above

        return fig
    """


    @render.text
    def q1_cluster_summary():

        _, cluster_df = q1_cluster_data()

        all_isos = list(
            Q1_state["data"]["iso3"]
            .dropna()
            .unique()
        )

        return get_cluster_summary_text(
            cluster_df,
            input.q1_health(),
            all_isos,
        )

    

    """
    QUESTION 2 (dynamic) RENDER LOGIC
    """
    # 2.1. Render logic: heatmap (static)
    @render.plot
    def q2_correlation_matrix():
        return q2_create_correlation_matrix(
            filter_data_q2_range(df),
            x_vars=education_vars,
            y_vars=health_vars
        )
    
    # Q2.2. FILTER DATA: when UI-input-values are changed, re-filter the displayed-data accordingly. 
    @reactive.calc  
    def q2_filtered_data_by_year_region():     # NOTE: This filter() function may be used across Q2-Q4. 
        # invoke dashboard_helpers.filter_data(...) 
        #   a helper function in Q2_dashboard_helpers.py
        return filter_data(
            df,
            year=input.year(),
            include_east="East Asia" in input.regions(),
            include_southeast="Southeast Asia" in input.regions(),
        )
    
    # Q2.3. DISPLAY SCATTER: Render the scatterplot (perhaps again, when the UI values changed)
    @render_plotly
    def Q2_scatterplot():
        fig = create_scatterplot(
            q2_filtered_data_by_year_region(),
            input.x_var(),
            input.y_var(),
            input.color_var(),
            input.year(),
            Q2_axis_ranges,
        )
        return fig




    """
    QUESTION 3 (dynamic) RENDER LOGIC
    """
    # 3.1. Render logic: heatmap (static)
    @render.plot
    def q3_correlation_matrix():
        return q3_create_correlation_matrix(
            filter_data_q3_range(df)
        )

    # 3.2. Render logic: single-year scatterplot (interactive)
    @reactive.calc
    def q3_filtered_data_by_year():     # NOTE: This filter() function may be used across Q2-Q4. 
        # invoke dashboard_helpers.filter_data(...) 
        #   a helper function in Q2_dashboard_helpers.py
        return filter_data(
            df,
            year=input.q3_scatter_year(),
            include_east=True,          # For Q3, east and southeast are always included
            include_southeast=True      # 
        )
    @render_plotly
    def q3_scatter():
        return create_single_year_scatter(
            q3_filtered_data_by_year(),
            Q3_axis_ranges,
            year=input.q3_scatter_year(),
            x_var=input.q3_scatter_x_var(),
            y_var=input.q3_scatter_y_var(),
        )
        

    # 3.3. Render logic: Anomaly barchart (unusually-high or unusually-low change-over-time; interactive)
    @render.plot
    def q3_anomaly_plot():
        return create_anomaly_plot(
            filter_data_q3_range(df),   # this 'filter by range' is a static range 2000-2019. 
            y_col=input.q3_anomaly_y_var(),
            x_col=input.q3_anomaly_x_var(),
        )

    # 3.5. Flagged countries (who started 2000-2019 with 95% or better sanitation metric (not much 'improvement' available))
    @render.text
    def q3_flagged_countries():
        return get_flagged_countries_text(
            filter_data_q3_range(df),   # this 'filter by range' is a static range 2000-2019. 
            y_col=input.q3_anomaly_y_var(),
            x_col=input.q3_anomaly_x_var(),
        )



    # ============================================================
    # QUESTION 4 - Render Logic (uses once-calculated Q4_state)
    # ============================================================

    @render_plotly
    def q4_scatter():

        return create_q4_scatter(
            Q4_state,
            input.q4_year(),
        )


    @render_plotly
    def q4_correlation():

        return create_q4_correlation_plot(
            Q4_state
        )


    @render_plotly
    def q4_heatmap():

        return create_q4_heatmap(
            Q4_state
        )
    


    






# ============================================================================
# PART 4: Run the app (do NOT change this!)
# ============================================================================
app = App(app_ui, server)
