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



"""
Q2 State SETUP
"""
# Q2 state: Import helper functions
from Q2_dashboard_helpers import (
    education_vars,
    health_vars,
    filter_data,
    compute_axis_ranges,
    create_scatterplot
)

# Q2 state:  Compute ranges for each variable (keep plotting consistent)
axis_ranges = compute_axis_ranges(
    df=df,
    x_vars=education_vars,
    y_vars=health_vars
)



"""
Q3 State SETUP
"""



"""
Q4 State SETUP
"""




# ============================================================================
# PART 2: Dashboard Structure (tabbed between: About, Q1, Q2, Q3, Q4)
# ============================================================================
app_ui = ui.page_navbar(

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
                
                **Key takeaways (by region): **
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
        "Q1",

        ui.h3("Question 1"),

        ui.p("Notebook integration pending")
    ),

    # ============================================================
    # Q2's Tab (Education vs. Health Outcome)
    # ============================================================

    ui.nav_panel(

        "Q2 - Education and Health",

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
                    "Interactive Scatter: Education vs Health Outcomes (E / SE Asia)"
                ),

                ui.div(
                    output_widget("Q2_scatterplot"),
                    style="max-width:1200px; margin:auto;"
                )
            )
        )
    ),

    # ============================================================
    # Q3's Tab
    # ============================================================

    ui.nav_panel(
        "Q3 - Sanitation and Health",

        ui.h3("Question 3"),

        ui.p("Notebook integration pending.")
    ),

    # ============================================================
    # Q4's Tab
    # ============================================================

    ui.nav_panel(
        "Q4 - Econ. and Health",

        ui.h3("Question 4"),

        ui.p("Notebook integration pending.")
    ),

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



    """
    QUESTION 1 (dynamic) RENDER LOGIC
    """
    # TODO

    

    """
    QUESTION 2 (dynamic) RENDER LOGIC
    """
    # Q2.1. FILTER DATA: when UI-input-values are changed, re-filter the displayed-data accordingly. 
    @reactive.calc  
    def filtered_data_by_year_region():     # NOTE: This filter() function may be used across Q2-Q4. 
        # invoke dashboard_helpers.filter_data(...) 
        #   a helper function in Q2_dashboard_helpers.py
        return filter_data(
            df,
            year=input.year(),
            include_east="East Asia" in input.regions(),
            include_southeast="Southeast Asia" in input.regions(),
        )
    
    # Q2.2. DISPLAY SCATTER: Render the scatterplot (perhaps again, when the UI values changed)
    @render_plotly
    def Q2_scatterplot():
        fig = create_scatterplot(
            filtered_data_by_year_region(),
            input.x_var(),
            input.y_var(),
            input.color_var(),
            input.year(),
            axis_ranges,
        )
        return fig




    """
    QUESTION 3 (dynamic) RENDER LOGIC
    """
    # TODO




    """
    # QUESTION 4 (dynamic) RENDER LOGIC
    """
    # TODO






# ============================================================================
# PART 4: Run the app (do NOT change this!)
# ============================================================================
app = App(app_ui, server)
