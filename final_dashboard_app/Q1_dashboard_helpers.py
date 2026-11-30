# ============================================================================
# Q1_dashboard_helpers.py
#
# Question 1:
# Regional Development Patterns
#
# Designer / Author: Elijah Schoeniger
# Integrated from teammate notebook.
#
# Architecture:
#   app.py owns dataframe
#   helper file owns plotting logic
#
# ============================================================================

import numpy as np
import pandas as pd

import plotly.graph_objects as go

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler



# ============================================================================
# CONSTANTS
# ============================================================================

DEFAULT_RANGE = (1980, 2010)
CRISIS_YEARS = (1997, 1998)
MIN_SPAN = 5

CRISIS_YEARS = (1997, 1998)

INDICATORS = {
    "gdp": (
        "gdp_per_capita_const2010usd",
        "GDP per capita (constant 2010 USD), log-scale"
    ),
    "life_exp": (
        "life_expectancy",
        "Life expectancy (years)"
    ),
    "infant_mort": (
        "infant_mortality",
        "Infant mortality"
    ),
    "u5_mort": (
        "under5_mortality",
        "Under-5 mortality"
    ),
    "sec_enroll": (
        "secondary_enrollment",
        "Secondary enrollment (%)"
    ),
    "sanitation": (
        "sanitation_basic_pct",
        "Basic sanitation (%)"
    ),
    "water": (
        "water_basic_pct",
        "Basic drinking water (%)"
    ),
}

LABEL = {
    k: v[1]
    for k, v in INDICATORS.items()
}

LOWER_IS_BETTER = {
    "infant_mort",
    "u5_mort",
}

HEALTH = (
    "life_exp",
    "infant_mort",
    "u5_mort",
)

RANKABLE = ("life_exp", "infant_mort", "u5_mort", "gdp", "sec_enroll", "sanitation", "water")
LATE_START = {"sanitation": 2000, "water": 2000}

SHORT_NAMES = {"KOR": "South Korea", "HKG": "Hong Kong", "LAO": "Laos", "BRN": "Brunei"}
COUNTRY_NAMES = {}
COUNTRY_REGION = {}


# Style
REGION_COLORS = {
    "East Asia": "#2a6fdb",
    "Southeast Asia": "#e07a1f",
}
CLUSTER_COLORS = ["#008a17", "#6a4ce2", "#ee7fac", "#f2a600", "#00b894"]
NO_CLUSTER = "Not clustered"
NO_CLUSTER_COLOR = "#8a8a8a"
INK = "#333"
FADED = 0.18
GRID = "#eee"
TEMPLATE = "simple_white"






# ============================================================================
# PREPARE DATA ONCE
#
# called from app.py startup
# ============================================================================

def prepare_q1_data(df):

    q1 = df.copy()

    rename_map = {
        "Country Code": "iso3",
        "Country Name": "country",
        "Year": "year",
    }

    for key, (source_col, _) in INDICATORS.items():
        rename_map[source_col] = key

    q1 = q1.rename(
        columns=rename_map
    )

    keep_cols = [
        "iso3",
        "country",
        "region",
        "year",
        *INDICATORS.keys(),
    ]

    q1 = q1[keep_cols].copy()

    # bugfix: initialize the constants COUNTRY_NAMES AND COUTNRY_REGION in prepare_q1_data()
    lookup = (
        q1
        .drop_duplicates("iso3")
        .set_index("iso3")
    )

    COUNTRY_NAMES.clear()
    COUNTRY_REGION.clear()

    COUNTRY_NAMES.update(
        lookup["country"].to_dict()
    )

    COUNTRY_REGION.update(
        lookup["region"].to_dict()
    )

    return {
        "data": q1
    }




# ============================================================================
# Q1 Helper Function
#
# PURPOSE:
#   Filter the prepared dataframe to a selected year range,
#   region, and/or subset of countries.
#
# USED BY:
#   Both the dumbbell chart and trajectory chart.
# ============================================================================

def apply_filters(df, start, end, region="All", countries=None):
    out = df[(df["year"] >= start) & (df["year"] <= end)]
    if region != "All":
        out = out[out["region"] == region]
    if countries:
        out = out[out["iso3"].isin(countries)]
    return out


# ============================================================================
# Q1 Helper Function
#
# PURPOSE:
#   Compute start-vs-end values for a metric over a selected
#   time window. Used by rankings and clustering.
#
# USED BY:
#   ranked_endpoints()
#   cluster_table()
# ============================================================================

def endpoints(df, metric, start, end, window=2):
    rows = []

    for iso, g in df.dropna(subset=[metric]).groupby("iso3"):

        s = g[g["year"].between(start, start + window)].head(1)
        e = g[g["year"].between(end - window, end)].tail(1)

        if s.empty or e.empty:
            continue

        rows.append(
            {
                "iso3": iso,
                "country": COUNTRY_NAMES[iso],
                "region": COUNTRY_REGION[iso],
                "start_year": int(s["year"].iloc[0]),
                "end_year": int(e["year"].iloc[0]),
                "start": s[metric].iloc[0],
                "end": e[metric].iloc[0],
            }
        )

    out = pd.DataFrame(rows)

    if not out.empty:
        out["change"] = out["end"] - out["start"]
        out["pct_change"] = (
            100 * out["change"] / out["start"]
        )

    return out


# ============================================================================
# Q1 Helper Function
#
# PURPOSE:
#   Group countries with similar GDP growth and health
#   improvement patterns using KMeans clustering.
#
# USED BY:
#   fig_trajectories()
#   cluster summary output
# ============================================================================

def cluster_table(df, health, start, end, k=3):

    g = endpoints(df, "gdp", start, end)
    h = endpoints(df, health, start, end)

    if g.empty or h.empty:
        return pd.DataFrame(
            columns=[
                "iso3",
                "country",
                "region",
                "gdp_growth_x",
                "health_change",
                "cluster",
            ]
        )

    g, h = g.set_index("iso3"), h.set_index("iso3")

    t = pd.DataFrame(
        {
            "country": g["country"],
            "region": g["region"],
            "gdp_growth_x": g["end"] / g["start"],
            "health_change": h["change"],
        }
    ).dropna()

    if health in LOWER_IS_BETTER:
        t["health_change"] = -t["health_change"]

    k = min(k, len(t))

    if k < 2:
        t["cluster"] = 0
        return t.reset_index()

    X = StandardScaler().fit_transform(
        np.column_stack(
            [
                np.log(t["gdp_growth_x"]),
                t["health_change"],
            ]
        )
    )

    t["cluster"] = KMeans(
        n_clusters=k,
        n_init=20,
        random_state=0,
    ).fit_predict(X)

    order = (
        t.groupby("cluster")["gdp_growth_x"]
        .mean()
        .sort_values()
        .index
    )

    t["cluster"] = t["cluster"].map(
        {
            c: i
            for i, c in enumerate(order)
        }
    )

    return t.reset_index()


# ============================================================================
# Q1 Helper Function
#
# PURPOSE:
#   Generate human-readable labels for KMeans clusters.
#
# USED BY:
#   fig_trajectories()
#   cluster summary output
# ============================================================================

def cluster_names(t, health):

    unit = (
        "yrs"
        if health == "life_exp"
        else "per 1,000"
    )

    sign = (
        -1
        if health in LOWER_IS_BETTER
        else 1
    )

    return {
        c:
        f"Group {c + 1}: GDP ×{s['gdp_growth_x'].median():.1f}, "
        f"{sign * s['health_change'].median():+.0f} {unit}"
        for c, s in t.groupby("cluster")
    }


# ============================================================================
# Q1 Helper Function
#
# PURPOSE:
#   Display a friendly message instead of failing when a
#   chart does not have enough data.
#
# USED BY:
#   fig_dumbbell()
#   fig_trajectories()
# ============================================================================

def empty_fig(message):

    fig = go.Figure()

    fig.add_annotation(
        text=message,
        showarrow=False,
        font=dict(
            size=15,
            color=INK,
        ),
    )

    fig.update_layout(
        template=TEMPLATE,
        height=400,
        xaxis_visible=False,
        yaxis_visible=False,
    )

    return fig



# ============================================================================
# Q1 Helper Function
#
# PURPOSE:
#   Compute rankings of countries according to improvement
#   over a selected time range.
#
# USED BY:
#   fig_dumbbell()
#
# RETURNS:
#   endpoint table sorted in the requested order.
# ============================================================================

def ranked_endpoints(
    df,
    metric,
    start,
    end,
    sort_by="change",
    pct=False,
    top_n=None,
):
    ep = endpoints(
        df,
        metric,
        start,
        end,
    )

    if ep.empty:
        return ep

    gain = (
        ep["pct_change"]
        if pct
        else ep["change"]
    )

    ep = ep.assign(
        improvement=(
            -gain
            if metric in LOWER_IS_BETTER
            else gain
        )
    )

    ep["rank"] = (
        ep["improvement"]
        .rank(
            ascending=False,
            method="min",
        )
        .astype(int)
    )

    if sort_by == "country":
        ep = ep.sort_values(
            "country"
        )

    elif sort_by in (
        "start",
        "end",
    ):
        ep = ep.sort_values(
            sort_by,
            ascending=(
                metric in LOWER_IS_BETTER
            ),
        )

    else:
        ep = ep.sort_values(
            "improvement",
            ascending=False,
        )

    if top_n:
        ep = ep.head(
            int(top_n)
        )

    return ep.iloc[::-1]




# ============================================================================
# Q1 Visualization 1
#
# PURPOSE:
#   Compare start and end values for a selected metric
#   and rank countries by improvement.
#
# USED BY:
#   q1_dumbbell render_plotly()
# ============================================================================

def fig_dumbbell(
    df,
    metric,
    start,
    end,
    sort_by="change",
    pct=False,
    top_n=None,
    pinned=(),
):

    ep = ranked_endpoints(
        df,
        metric,
        start,
        end,
        sort_by,
        pct,
        top_n,
    )

    if ep.empty:

        late = LATE_START.get(metric)

        hint = (
            f"<br>This series starts in {late}; "
            f"move the start year to {late} or later."
            if late
            else ""
        )

        return empty_fig(
            f"No {LABEL[metric].lower()} data "
            f"at both ends of {start}-{end}."
            f"{hint}"
        )

    pinned = set(pinned)

    ep = ep.assign(
        alpha=[
            1.0
            if (
                not pinned
                or i in pinned
            )
            else FADED + 0.1
            for i in ep["iso3"]
        ]
    )

    fmt = (
        ",.0f"
        if metric == "gdp"
        else ".1f"
    )

    # BUGFIX: explicitly index customdata fields in hovertemplate;
    # Plotly cannot format the entire customdata row as a scalar value.
    hover = (
        "<b>%{customdata[0]}</b>"
        " · rank %{customdata[7]}<br>"
        f"%{{customdata[1]}}: %{{customdata[3]:{fmt}}}<br>"
        f"%{{customdata[2]}}: %{{customdata[4]:{fmt}}}<br>"
        f"Change: %{{customdata[5]:{fmt}}} "
        "(%{customdata[6]:+.0f}%)"
        "<extra></extra>"
    )

    cols = [
        "country",
        "start_year",
        "end_year",
        "start",
        "end",
        "change",
        "pct_change",
        "rank",
        "iso3",
    ]

    customdata = (
        ep[cols]
        .astype(object)
        .where(
            ep[cols].notna(),
            None,
        )
        .values
    )

    fig = go.Figure()

    for _, r in ep.iterrows():

        fig.add_trace(
            go.Scatter(
                x=[
                    r["start"],
                    r["end"],
                ],
                y=[
                    r["country"],
                    r["country"],
                ],
                mode="lines",
                hoverinfo="skip",
                showlegend=False,
                line=dict(
                    color=REGION_COLORS.get(
                        r["region"],
                        "#999",
                    ),
                    width=6
                    if r["iso3"] in pinned
                    else 4,
                ),
                opacity=(
                    (
                        0.9
                        if r["iso3"] in pinned
                        else 0.35
                    )
                    * r["alpha"]
                ),
            )
        )

    fig.add_trace(
        go.Scatter(
            x=ep["start"],
            y=ep["country"],
            mode="markers",
            name=f"{start}",
            marker=dict(
                size=10,
                color="white",
                opacity=ep["alpha"],
                line=dict(
                    width=2,
                    color="#555",
                ),
            ),
            customdata=customdata,
            hovertemplate=hover,
        )
    )

    for region, color in REGION_COLORS.items():

        sub = ep[
            ep["region"] == region
        ]

        if not sub.empty:

            fig.add_trace(
                go.Scatter(
                    x=sub["end"],
                    y=sub["country"],
                    mode="markers",
                    name=f"{end}, {region}",
                    marker=dict(
                        size=12,
                        color=color,
                        opacity=sub["alpha"],
                        line=dict(
                            width=2,
                            color="white",
                        ),
                    ),
                    customdata=(
                        sub[cols]
                        .astype(object)
                        .where(
                            sub[cols].notna(),
                            None,
                        )
                        .values
                    ),
                    hovertemplate=hover,
                )
            )

    labels = [
        (
            f"   {r['pct_change']:+.0f}%"
            if pct
            else f"   {r['change']:+{fmt}}"
        )
        for _, r in ep.iterrows()
    ]

    fig.add_trace(
        go.Scatter(
            x=ep[
                ["start", "end"]
            ].max(axis=1),
            y=ep["country"],
            mode="text",
            text=labels,
            textposition="middle right",
            textfont=dict(
                size=11,
                color=INK,
            ),
            hoverinfo="skip",
            showlegend=False,
            cliponaxis=False,
        )
    )

    better = (
        "drop"
        if metric in LOWER_IS_BETTER
        else "gain"
    )

    kind = (
        "percent"
        if pct
        else "absolute"
    )

    sort_text = {
        "change":
            f"largest {kind} {better}",
        "end":
            f"best {end} value",
        "start":
            f"best {start} value",
        "country":
            "country name",
    }[sort_by]

    fig.update_layout(
        template=TEMPLATE,
        height=max(
            300,
            32 * len(ep) + 150,
        ),
        title=dict(
            text=
            f"{LABEL[metric]}, {start} → {end}"
            f"<br><sup>"
            f"Hollow = {start}, filled = {end}"
            f" · sorted by {sort_text}"
            f" · number = {kind} change"
            f"</sup>",
            x=0,
            xref="paper",
        ),
        xaxis=dict(
            title=LABEL[metric],
            type=(
                "log"
                if metric == "gdp"
                else "linear"
            ),
            showgrid=True,
            gridcolor=GRID,
            tickprefix="$"
            if metric == "gdp"
            else "",
        ),
        yaxis=dict(
            title=None,
            categoryorder="array",
            categoryarray=list(
                ep["country"]
            ),
            showline=False,
            ticks="",
        ),
        legend=dict(
            orientation="h",
            y=1.01,
            yanchor="bottom",
            x=1,
            xanchor="right",
        ),
        margin=dict(
            t=90,
            l=110,
            r=70,
            b=50,
        ),
        hovermode="closest",
    )

    return fig



# ============================================================================
# Q1 Helper Function
#
# PURPOSE:
#   Reduce label overlap within trajectory animations.
#
# USED BY:
#   fig_trajectories()
# ============================================================================

LABEL_SLOTS = [
    ("middle right", 1, 0),
    ("top right", 1, 1),
    ("bottom right", 1, -1),
    ("middle left", -1, 0),
    ("top left", -1, 1),
    ("bottom left", -1, -1),
]

def place_labels(points):

    placed = []
    out = {}

    for key, x, y, text in sorted(
        points,
        key=lambda p: -p[2],
    ):

        w = (
            0.0075 * len(text)
            + 0.012
        )

        h = 0.034

        best = None

        for (
            name,
            side,
            lift,
        ) in LABEL_SLOTS:

            x0 = (
                x + 0.012
                if side > 0
                else x - 0.012 - w
            )

            y0 = (
                y + lift * 0.03 - h / 2
            )

            box = (
                x0,
                y0,
                x0 + w,
                y0 + h,
            )

            if best is None:
                best = (name, box)

            if all(
                (
                    box[2] < b[0]
                    or box[0] > b[2]
                    or box[3] < b[1]
                    or box[1] > b[3]
                )
                for b in placed
            ):
                best = (name, box)
                break

        placed.append(
            best[1]
        )

        out[key] = best[0]

    return out




# fig_trajectories - animate
def fig_trajectories(df, health, start, end, color_by="cluster", k=3, log_x=True, marks="5",
                     show_crisis=True, pinned=(), crisis_years=CRISIS_YEARS):
    d = df.dropna(subset=["gdp", health])
    if d.empty:
        return empty_fig(f"No GDP and {LABEL[health].lower()} data in {start}–{end}"), None
    pinned = set(pinned) & set(d["iso3"])

    t = cluster_table(df, health, start, end, k) if color_by == "cluster" else None
    if t is not None:
        member = t.set_index("iso3")["cluster"].to_dict()
        names = cluster_names(t, health)

    def group_of(iso):
        if t is None:
            region = COUNTRY_REGION[iso]
            return region, REGION_COLORS.get(region, "#999")
        c = member.get(iso)
        if c is None:
            return NO_CLUSTER, NO_CLUSTER_COLOR
        return names[c], CLUSTER_COLORS[c % len(CLUSTER_COLORS)]

    fx = np.log10 if log_x else (lambda v: v)
    gx = fx(d["gdp"])
    x_pad = 0.04 * (gx.max() - gx.min())
    x_lo, x_hi = gx.min() - x_pad, gx.max() + 3 * x_pad
    y_pad = 0.06 * (d[health].max() - d[health].min())
    y_lo, y_hi = d[health].min() - y_pad, d[health].max() + y_pad

    isos = sorted(d["iso3"].unique(), key=lambda i: (group_of(i)[0] == NO_CLUSTER, group_of(i)[0], COUNTRY_NAMES[i]))
    paths = {iso: d[d["iso3"] == iso] for iso in isos}
    group_order = list(dict.fromkeys(group_of(i)[0] for i in isos))
    group_color = {group_of(i)[0]: group_of(i)[1] for i in isos}
    years = sorted(d["year"].unique())
    alpha = {iso: 1.0 if (not pinned or iso in pinned) else FADED for iso in isos}

    def mark_sizes(g):
        if marks == "none":
            return [0] * len(g)
        return [5 if (marks == "1" or y % 5 == 0) else 0 for y in g["year"]]

    def trail(iso, year):
        g = paths[iso]
        g = g[g["year"] <= year]
        return go.Scatter(x=g["gdp"], y=g[health], customdata=g["year"], marker=dict(size=mark_sizes(g)))

    def head_traces(year):
        per_group = {grp: [] for grp in group_order}
        for iso in isos:
            g = paths[iso]
            g = g[g["year"] <= year]
            if not g.empty:
                per_group[group_of(iso)[0]].append((iso, g.iloc[-1]))
        pts = [(iso, (fx(r["gdp"]) - x_lo) / (x_hi - x_lo), (r[health] - y_lo) / (y_hi - y_lo), COUNTRY_NAMES[iso])
               for rows in per_group.values() for iso, r in rows if alpha[iso] == 1.0]
        slots = place_labels(pts)
        out = []
        for grp in group_order:
            rows = per_group[grp]
            out.append(go.Scatter(
                x=[r["gdp"] for _, r in rows], y=[r[health] for _, r in rows],
                text=[COUNTRY_NAMES[iso] if alpha[iso] == 1.0 else "" for iso, _ in rows],
                textposition=[slots.get(iso, "middle right") for iso, _ in rows] or "middle right",
                customdata=[[COUNTRY_NAMES[iso], int(r["year"]), iso] for iso, r in rows],
                marker=dict(opacity=[alpha[iso] for iso, _ in rows]),
            ))
        return out

    fig = go.Figure()
    trail_idx, head_idx = [], []
    for iso in isos:
        g = paths[iso]
        group, col = group_of(iso)
        name = COUNTRY_NAMES[iso]
        fig.add_trace(go.Scatter(x=g["gdp"], y=g[health], mode="lines", legendgroup=group, showlegend=False,
                                 line=dict(color=col, width=1.5), opacity=0.25 * alpha[iso], hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[g["gdp"].iloc[0]], y=[g[health].iloc[0]], mode="markers",
                                 legendgroup=group, showlegend=False, hoverinfo="skip", opacity=alpha[iso],
                                 marker=dict(size=6, color="white", line=dict(width=1.5, color=col))))
        if show_crisis:
            crisis = g[g["year"].isin(crisis_years)]
            fig.add_trace(go.Scatter(
                x=crisis["gdp"], y=crisis[health], mode="markers", legendgroup=group, showlegend=False,
                opacity=alpha[iso], marker=dict(symbol="x-thin", size=7, line=dict(width=1.5, color="#555")),
                customdata=crisis["year"], meta=iso,
                hovertemplate=f"<b>{name}</b> %{{customdata}} (Asian financial crisis)<extra></extra>",
            ))
        fig.add_trace(go.Scatter(
            x=g["gdp"], y=g[health], customdata=g["year"], mode="lines+markers", meta=iso,
            legendgroup=group, showlegend=False, opacity=alpha[iso],
            line=dict(color=col, width=3.5 if iso in pinned else 2.5),
            marker=dict(size=mark_sizes(g), color=col, opacity=1, line=dict(width=0)),
            hovertemplate=f"<b>{name}</b> %{{customdata}}<br>GDP per capita: $%{{x:,.0f}}<br>"
                          f"{LABEL[health]}: %{{y:.1f}}<br><i>click to pin</i><extra></extra>",
        ))
        trail_idx.append(len(fig.data) - 1)

    for grp, tr in zip(group_order, head_traces(years[-1])):
        fig.add_trace(go.Scatter(
            x=tr.x, y=tr.y, text=tr.text, textposition=tr.textposition, customdata=tr.customdata,
            mode="markers+text", name=grp, legendgroup=grp, cliponaxis=False,
            textfont=dict(size=11, color=INK),
            marker=dict(size=11, color=group_color[grp], opacity=tr.marker.opacity,
                        line=dict(width=2, color="white")),
            hovertemplate="<b>%{customdata[0]}</b> %{customdata[1]}<br>GDP per capita: $%{x:,.0f}<br>"
                          f"{LABEL[health]}: %{{y:.1f}}<br><i>click to pin</i><extra></extra>",
        ))
        head_idx.append(len(fig.data) - 1)

    def watermark(year):
        top = health in LOWER_IS_BETTER
        return [dict(text=str(year), xref="paper", yref="paper", x=0.98, y=0.96 if top else 0.04,
                     xanchor="right", yanchor="top" if top else "bottom", showarrow=False,
                     font=dict(size=64, color="#e4e4e4"))]



    # DEBUGGING (count # traces in trajectory animation)
    print(
        "Animated trace count:",
        len(trail_idx + head_idx)
    )
    # DEBUGGING above


    # BUG - at render-time, the frames aren't being registed properly in the browser widget
    fig.frames = [  
        go.Frame(name=str(y), traces=trail_idx + head_idx,
                 data=[trail(iso, y) for iso in isos] + head_traces(y),
                 layout=dict(annotations=watermark(y)))
        for y in years
    ]
    step = dict(mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))
    play = dict(frame=dict(duration=350, redraw=True), transition=dict(duration=250, easing="linear"),
                fromcurrent=False, mode="immediate")
    notes = ["Hollow dot = first year"]
    if marks != "none":
        notes.append("small dots = every year" if marks == "1" else "small dots = every 5 years")
    if show_crisis:
        notes.append(f"× = {crisis_years[0]}–{str(crisis_years[-1])[-2:]} Asian financial crisis")
    if t is not None:
        notes.append("colour = similar GDP growth and health gain (KMeans)")
    xaxis = dict(title=f"GDP per capita (constant 2010 US$, {'log' if log_x else 'linear'} scale)",
                 type="log" if log_x else "linear", range=[x_lo, x_hi], showgrid=True, gridcolor=GRID,
                 tickformat="$,")
    if log_x:
        xaxis["tickvals"] = [200, 500, 1000, 2000, 5000, 10000, 20000, 50000]
    fig.update_layout(
        template=TEMPLATE, height=680, annotations=watermark(years[-1]),     # DEBUGGING: was ...years[-1]
        title=dict(text=f"GDP per capita vs {LABEL[health].lower()}, {start}–{end}"
                        f"<br><sup>{' · '.join(notes)}</sup>", x=0, xref="paper"),
        xaxis=xaxis, yaxis=dict(title=LABEL[health], range=[y_lo, y_hi], showgrid=True, gridcolor=GRID),
        hovermode="closest",
        legend=dict(orientation="h", y=1.0, yanchor="bottom", x=1, xanchor="right", itemsizing="constant"),
        margin=dict(t=110, r=30, b=40),
        updatemenus=[dict(type="buttons", direction="left", showactive=False,
                          x=0, xanchor="left", y=-0.2, yanchor="top", pad=dict(t=0, r=10),
                          buttons=[dict(label="▶ Play", method="animate", args=[None, play]),
                                   dict(label="❚❚ Pause", method="animate", args=[[None], step])])],
        sliders=[dict(active=len(years) - 1, x=0.16, len=0.84, y=-0.2, yanchor="top", pad=dict(t=0, b=10),
                      currentvalue=dict(visible=False),
                      steps=[dict(label=str(y) if (y % 5 == 0 or y in (years[0], years[-1])) else "",
                                  method="animate", args=[[str(y)], step]) for y in years])],
    )


    # DEBUGGING
    print(
        "Frames:",
        len(fig.frames)
    )

    if fig.frames:
        print(
            "Frame trace count:",
            len(fig.frames[0].data)
        )

    print(
        "Base trace count:",
        len(fig.data)
    )

    print(
        "Frame names:"
    )

    print(
        [f.name for f in fig.frames[:5]]
    )
    # DEBUGGING above


    return fig, t



# get a summary of clusters (for the animation)
def get_cluster_summary_text(
    t,
    health,
    all_isos,
):
    if t is None:
        return ""

    if t.empty:
        return (
            "Not enough countries "
            "to create clusters."
        )

    names = cluster_names(
        t,
        health,
    )

    lines = []

    for cluster_id, sub in t.groupby(
        "cluster"
    ):
        countries = ", ".join(
            sorted(sub["country"])
        )

        lines.append(
            f"{names[cluster_id]}: "
            f"{countries}"
        )

    clustered = set(t["iso3"])

    left_out = sorted(
        [
            iso
            for iso in all_isos
            if iso not in clustered
        ]
    )

    if left_out:

        lines.append(
            "Not clustered: "
            + ", ".join(left_out)
        )

    return "\n\n".join(lines)