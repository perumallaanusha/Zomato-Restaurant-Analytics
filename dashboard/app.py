"""Interactive Zomato Restaurant Analytics dashboard."""

from __future__ import annotations

from huggingface_hub import hf_hub_download
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    availability_metrics,
    available_cuisine_labels,
    find_project_root,
    filter_listings,
    grouped_label_metrics,
    load_listings,
    price_band,
)


st.set_page_config(
    page_title="Zomato | Restaurant Intelligence",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parents[1]

@st.cache_data
def get_dataset_path():
    token = st.secrets["HF_TOKEN"]

    return hf_hub_download(
        repo_id="anusha-perumalla/zomato-bengaluru-restaurant-data",
        filename="data/zomato_cleaned.csv",
        repo_type="dataset",
        token=token,
    )

DATA_PATH = Path(get_dataset_path())

COLORS = {
    "ink": "#202A35",
    "muted": "#6B7785",
    "tomato": "#C44D42",
    "tomato_light": "#F5E5E2",
    "green": "#477B66",
    "gold": "#D49A3A",
    "blue": "#477A9E",
    "gray": "#A7B0B8",
}
PALETTE = [COLORS["tomato"], COLORS["green"], COLORS["gold"], COLORS["blue"], "#8064A2", "#6F9E8A"]


st.markdown(
    """
    <style>
      html, body, [class*="css"] { font-family: 'Segoe UI', Arial, sans-serif; }
      h1, h2, h3 { font-family: 'Segoe UI', Arial, sans-serif; color: #202A35; }
      .block-container { padding-top: 1.6rem; padding-bottom: 2.4rem; max-width: 1500px; }
      [data-testid="stSidebar"] { background: #F4F1EC; border-right: 1px solid #E7E1D8; }
      [data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #E9E6E1;
        padding: 1rem 1.05rem; border-radius: 14px; box-shadow: 0 3px 12px rgba(34,44,54,.04); }
      [data-testid="stMetricLabel"] { color: #6B7785; font-weight: 600; }
      [data-testid="stMetricValue"] { color: #202A35; font-family: 'Segoe UI', Arial, sans-serif; }
      .hero { background: linear-gradient(115deg,#25333C 0%,#354B4A 62%,#497965 100%);
        border-radius: 20px; padding: 1.6rem 1.8rem; color: #fff; margin-bottom: 1.2rem; }
      .hero h1 { color: white; font-size: 2rem; margin: .1rem 0 .4rem 0; }
      .hero p { color: #E8F0ED; margin: 0; font-size: 1rem; }
      .eyebrow { text-transform: uppercase; letter-spacing: .12em; font-size: .72rem;
        font-weight: 700; color: #E9B994; }
      .section-note { color: #6B7785; font-size: .92rem; }
      .stTabs [data-baseweb="tab-list"] { gap: .35rem; }
      .stTabs [data-baseweb="tab"] { background: #F4F1EC; border-radius: 10px 10px 0 0; padding: .7rem 1rem; }
      .stTabs [aria-selected="true"] { color: #A63F36; }
      @media (max-width: 700px) { .hero { padding: 1.2rem; } .hero h1 { font-size: 1.55rem; } }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def get_data(csv_path: str, modified_ns: int, file_size: int) -> pd.DataFrame:
    """Streamlit cache wrapper for the efficient project data loader."""
    return load_listings(csv_path)


def empty_state(message: str = "No listings match these filters.") -> None:
    st.info(message)


def plotly_chart(fig: go.Figure, *, height: int | None = None) -> None:
    if height is not None:
        fig.update_layout(height=height)
    fig.update_layout(
        template="plotly_white",
        font={"family": "DM Sans, sans-serif", "color": COLORS["ink"]},
        title={"font": {"family": "Manrope, sans-serif", "size": 17}},
        margin={"l": 12, "r": 16, "t": 56, "b": 12},
        legend_title_text="",
    )
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def availability_chart(data: pd.DataFrame, column: str, title: str) -> None:
    summary = availability_metrics(data, column)
    if data.empty:
        empty_state()
        return
    fig = px.bar(
        summary,
        x="availability",
        y="listing_count",
        color="availability",
        text=summary.apply(lambda row: f"{int(row.listing_count):,} ({row.percent:.1f}%)", axis=1),
        color_discrete_map={"Yes": COLORS["green"], "No": COLORS["tomato"], "Unknown": COLORS["gray"]},
        title=title,
        labels={"availability": "Availability", "listing_count": "Restaurant listings"},
    )
    fig.update_traces(textposition="outside", hovertemplate="%{x}<br>Listings: %{y:,}<extra></extra>")
    fig.update_layout(showlegend=False, yaxis_title="Restaurant listings", xaxis_title="")
    plotly_chart(fig, height=360)


def render_sidebar(data: pd.DataFrame) -> pd.DataFrame:
    """Collect global filters and return one-row-per-listing filtered data."""
    st.sidebar.markdown("## Explore the data")
    st.sidebar.caption("Filters apply across all dashboard sections.")

    locations = sorted(data["location"].dropna().unique().tolist(), key=str.casefold)
    selected_locations = st.sidebar.multiselect(
        "Location", options=locations, default=[], help="Leave empty to include every location."
    )

    cuisine_labels = available_cuisine_labels(data)
    selected_cuisines = st.sidebar.multiselect(
        "Cuisine", options=cuisine_labels, default=[],
        help="A listing is included if it has any selected cuisine. It is still counted once.",
    )

    rate_values = data["rate"].dropna()
    rating_range = None
    include_missing_rating = True
    if not rate_values.empty:
        rate_min, rate_max = float(rate_values.min()), float(rate_values.max())
        if rate_min < rate_max:
            rating_range = st.sidebar.slider(
                "Rating range", min_value=rate_min, max_value=rate_max,
                value=(rate_min, rate_max), step=0.1,
            )
        else:
            st.sidebar.caption(f"Only one numeric rating value: {rate_min:.1f}")
            rating_range = (rate_min, rate_max)
        include_missing_rating = st.sidebar.checkbox(
            "Include listings without a rating", value=True
        )
    else:
        st.sidebar.caption("No numeric ratings are available in the dataset.")

    cost_values = data["approx_cost_for_two_people"].dropna()
    cost_range = None
    include_missing_cost = True
    if not cost_values.empty:
        cost_min, cost_max = float(cost_values.min()), float(cost_values.max())
        if cost_min < cost_max:
            cost_range = st.sidebar.slider(
                "Approximate cost for two (INR)", min_value=cost_min, max_value=cost_max,
                value=(cost_min, cost_max), step=50.0,
            )
        else:
            st.sidebar.caption(f"Only one cost value: INR {cost_min:,.0f}")
            cost_range = (cost_min, cost_max)
        include_missing_cost = st.sidebar.checkbox(
            "Include listings without a cost", value=True
        )
    else:
        st.sidebar.caption("No cost estimates are available in the dataset.")

    online_filter = st.sidebar.selectbox("Online ordering", ["All", "Yes", "No", "Unknown"])
    booking_filter = st.sidebar.selectbox("Table booking", ["All", "Yes", "No", "Unknown"])
    st.sidebar.divider()
    st.sidebar.caption("Source: data/zomato_cleaned.csv · one CSV row = one listing")

    return filter_listings(
        data,
        locations=selected_locations,
        cuisines=selected_cuisines,
        rating_range=rating_range,
        include_missing_rating=include_missing_rating,
        cost_range=cost_range,
        include_missing_cost=include_missing_cost,
        online_order=online_filter,
        book_table=booking_filter,
    )


def build_location_metrics(data: pd.DataFrame) -> pd.DataFrame:
    if data.empty:
        return pd.DataFrame(columns=["location", "listing_count", "rated_count", "average_rating", "total_votes", "average_cost"])
    return (
        data.dropna(subset=["location"])
        .groupby("location", as_index=False)
        .agg(
            listing_count=("_listing_id", "nunique"),
            rated_count=("rate", "count"),
            average_rating=("rate", "mean"),
            total_votes=("votes", "sum"),
            average_cost=("approx_cost_for_two_people", "mean"),
        )
    )


def draw_overview(data: pd.DataFrame) -> None:
    st.subheader("Overview")
    if data.empty:
        empty_state("No listings match the current filters. Adjust the sidebar to see KPIs and charts.")
        return

    known_order = data["online_order"].isin(["Yes", "No"])
    known_booking = data["book_table"].isin(["Yes", "No"])
    order_pct = data.loc[known_order, "online_order"].eq("Yes").mean() * 100 if known_order.any() else np.nan
    booking_pct = data.loc[known_booking, "book_table"].eq("Yes").mean() * 100 if known_booking.any() else np.nan
    total_votes = data["votes"].sum(min_count=1)

    cards = st.columns(3)
    values = [
        ("Restaurant listings", f"{data['_listing_id'].nunique():,}", "One row is counted once, even when it has multiple cuisine labels."),
        ("Average rating", f"{data['rate'].mean():.2f} / 5" if data["rate"].notna().any() else "N/A", f"{data['rate'].notna().sum():,} listings with numeric ratings"),
        ("Average cost for two", f"INR {data['approx_cost_for_two_people'].mean():,.0f}" if data["approx_cost_for_two_people"].notna().any() else "N/A", f"{data['approx_cost_for_two_people'].notna().sum():,} listings with a cost estimate"),
        ("Total votes", f"{total_votes:,.0f}" if pd.notna(total_votes) else "N/A", f"{data['votes'].notna().sum():,} listings with vote data"),
        ("Online ordering", f"{order_pct:.1f}%" if pd.notna(order_pct) else "N/A", f"{int(known_order.sum()):,} listings with a Yes/No flag"),
        ("Table booking", f"{booking_pct:.1f}%" if pd.notna(booking_pct) else "N/A", f"{int(known_booking.sum()):,} listings with a Yes/No flag"),
    ]
    for index, (label, value, help_text) in enumerate(values):
        with cards[index % 3]:
            st.metric(label, value, help=help_text)

    st.markdown(
        '<p class="section-note">KPIs respond to the sidebar filters. Averages use available values only; missing ratings, costs, and service flags are not treated as zero.</p>',
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)
    loc = build_location_metrics(data).sort_values("listing_count", ascending=False).head(10)
    with left:
        st.markdown("#### Where listings are concentrated")
        if loc.empty:
            empty_state()
        else:
            fig = px.bar(loc.sort_values("listing_count"), x="listing_count", y="location", orientation="h",
                         color="listing_count", color_continuous_scale=["#E9C6B6", COLORS["tomato"]],
                         hover_data={"listing_count": ":,", "rated_count": ":,"},
                         labels={"listing_count": "Restaurant listings", "location": "Location"})
            fig.update_layout(coloraxis_showscale=False, title="Top Locations in the Current View")
            plotly_chart(fig, height=430)
    with right:
        st.markdown("#### Rating snapshot")
        ratings = data["rate"].dropna()
        if ratings.empty:
            empty_state("No numeric ratings are available for the current selection.")
        else:
            fig = px.histogram(data.dropna(subset=["rate"]), x="rate", nbins=16,
                               color_discrete_sequence=[COLORS["green"]],
                               labels={"rate": "Rating (out of 5)", "count": "Listings"},
                               title="Distribution of Available Ratings")
            fig.update_layout(yaxis_title="Restaurant listings", bargap=0.08)
            plotly_chart(fig, height=430)


def draw_location_analysis(data: pd.DataFrame) -> None:
    st.subheader("Location analysis")
    if data.empty:
        empty_state()
        return
    metrics = build_location_metrics(data)
    if metrics.empty:
        empty_state("No location values are available for this filter selection.")
        return

    top, ratings = st.columns(2)
    with top:
        st.markdown("#### Top 10 locations by listing count")
        top10 = metrics.nlargest(10, "listing_count").sort_values("listing_count")
        fig = px.bar(top10, x="listing_count", y="location", orientation="h",
                     color_discrete_sequence=[COLORS["tomato"]],
                     hover_data={"listing_count": ":,", "total_votes": ":,"},
                     labels={"listing_count": "Restaurant listings", "location": "Location"})
        fig.update_layout(title="Top Locations", showlegend=False)
        plotly_chart(fig, height=450)
    with ratings:
        st.markdown("#### Average ratings by location")
        max_rated = max(1, int(metrics["rated_count"].max()))
        threshold = st.number_input("Minimum rated listings per location", min_value=1,
                                    max_value=max_rated, value=min(30, max_rated), step=1,
                                    key="location_rating_min")
        rated_locations = metrics.loc[metrics["rated_count"] >= threshold].nlargest(15, "average_rating")
        if rated_locations.empty:
            empty_state("No location meets that rated-listing threshold.")
        else:
            fig = px.bar(rated_locations.sort_values("average_rating"), x="average_rating", y="location",
                         orientation="h", color="average_rating", color_continuous_scale="YlGn",
                         range_x=[0, 5], hover_data={"rated_count": ":,", "average_rating": ":.2f"},
                         labels={"average_rating": "Average rating (out of 5)", "location": "Location", "rated_count": "Rated listings"})
            fig.update_layout(title="Highest Location Ratings", coloraxis_showscale=False)
            plotly_chart(fig, height=450)

    st.markdown("#### Restaurant distribution by location")
    dist = metrics.sort_values("listing_count", ascending=False)
    fig = px.histogram(dist, x="listing_count", nbins=20,
                       color_discrete_sequence=[COLORS["blue"]],
                       labels={"listing_count": "Listings per location", "count": "Number of locations"},
                       title="How Listing Counts Vary Across Locations")
    fig.update_layout(yaxis_title="Number of locations")
    plotly_chart(fig, height=350)

    st.markdown("#### Interactive location comparison")
    metric_labels = {
        "Restaurant listings": "listing_count",
        "Average rating": "average_rating",
        "Total votes": "total_votes",
        "Average cost for two": "average_cost",
    }
    metric_label = st.selectbox("Compare locations by", list(metric_labels), key="location_metric")
    value_column = metric_labels[metric_label]
    comparison = metrics.dropna(subset=[value_column]).nlargest(20, value_column).sort_values(value_column)
    if comparison.empty:
        empty_state(f"No values are available for {metric_label.lower()}.")
    else:
        axis = {
            "listing_count": "Restaurant listings",
            "average_rating": "Average rating (out of 5)",
            "total_votes": "Total votes",
            "average_cost": "Average cost for two (INR)",
        }[value_column]
        fig = px.bar(comparison, x=value_column, y="location", orientation="h",
                     color=value_column, color_continuous_scale="Tealgrn",
                     hover_data={"listing_count": ":,", "rated_count": ":,", "average_rating": ":.2f", "total_votes": ":,", "average_cost": ":.0f"},
                     labels={value_column: axis, "location": "Location"}, title=f"Top 20 Locations by {metric_label}")
        fig.update_layout(coloraxis_showscale=False)
        plotly_chart(fig, height=650)


def draw_cuisine_analysis(data: pd.DataFrame) -> None:
    st.subheader("Cuisine analysis")
    if data.empty:
        empty_state()
        return
    labels = grouped_label_metrics(data, "cuisines", "cuisine")
    if labels.empty:
        empty_state("Cuisine information is not available for this selection.")
        return

    popular, averages = st.columns(2)
    with popular:
        st.markdown("#### Most popular cuisines")
        top10 = labels.nlargest(10, "listing_count").sort_values("listing_count")
        fig = px.bar(top10, x="listing_count", y="cuisine", orientation="h",
                     color_discrete_sequence=[COLORS["tomato"]],
                     hover_data={"listing_count": ":,", "rated_count": ":,"},
                     labels={"listing_count": "Listings with cuisine", "cuisine": "Cuisine"},
                     title="Top 10 Cuisine Labels")
        plotly_chart(fig, height=480)
    with averages:
        st.markdown("#### Cuisine-wise average ratings")
        max_n = max(1, int(labels["rated_count"].max()))
        min_n = st.number_input("Minimum rated listings per cuisine", min_value=1,
                                max_value=max_n, value=min(20, max_n), step=1,
                                key="cuisine_rating_min")
        rated_cuisines = labels.loc[labels["rated_count"] >= min_n].nlargest(10, "average_rating")
        if rated_cuisines.empty:
            empty_state("No cuisine label meets that rated-listing threshold.")
        else:
            fig = px.bar(rated_cuisines.sort_values("average_rating"), x="average_rating", y="cuisine",
                         orientation="h", color="average_rating", color_continuous_scale="YlGn",
                         range_x=[0, 5], hover_data={"rated_count": ":,", "listing_count": ":,", "average_rating": ":.2f"},
                         labels={"average_rating": "Average rating (out of 5)", "cuisine": "Cuisine", "rated_count": "Rated listings"},
                         title="Cuisine Ratings (Minimum Sample Applied)")
            fig.update_layout(coloraxis_showscale=False)
            plotly_chart(fig, height=480)

    st.markdown("#### Cuisine popularity comparison")
    comparison = labels.nlargest(25, "listing_count").sort_values("listing_count")
    fig = px.bar(comparison, x="listing_count", y="cuisine", orientation="h",
                 color="listing_count", color_continuous_scale="OrRd",
                 hover_data={"listing_count": ":,", "rated_count": ":,"},
                 labels={"listing_count": "Listings with cuisine", "cuisine": "Cuisine"},
                 title="Compare Popularity Across the Top 25 Cuisine Labels")
    fig.update_layout(coloraxis_showscale=False)
    plotly_chart(fig, height=650)
    st.caption("A listing with several cuisine labels appears once under each label in these cuisine charts. Overall listing KPIs still count each CSV row once.")


def draw_rating_analysis(data: pd.DataFrame) -> None:
    st.subheader("Customer rating analysis")
    if data.empty:
        empty_state()
        return

    left, right = st.columns(2)
    rated = data.dropna(subset=["rate"])
    with left:
        st.markdown("#### Rating distribution")
        if rated.empty:
            empty_state("No numeric ratings are available for these filters.")
        else:
            fig = px.histogram(rated, x="rate", nbins=18, marginal="box",
                               color_discrete_sequence=[COLORS["green"]],
                               labels={"rate": "Rating (out of 5)", "count": "Listings"},
                               title="Available Restaurant Ratings")
            fig.update_layout(yaxis_title="Restaurant listings", bargap=0.06)
            plotly_chart(fig, height=420)
    with right:
        st.markdown("#### Ratings by restaurant type")
        types = grouped_label_metrics(data, "rest_type", "restaurant_type", min_rated_listings=5)
        st.caption("Type averages include only labels with at least five rated listings.")
        if types.empty:
            empty_state("Not enough rated restaurant-type listings to compare (minimum 5).")
        else:
            top_types = types.nlargest(15, "average_rating").sort_values("average_rating")
            fig = px.bar(top_types, x="average_rating", y="restaurant_type", orientation="h",
                         range_x=[0, 5], color="average_rating", color_continuous_scale="YlGn",
                         hover_data={"rated_count": ":,", "listing_count": ":,"},
                         labels={"average_rating": "Average rating (out of 5)", "restaurant_type": "Restaurant type", "rated_count": "Rated listings"},
                         title="Restaurant Types by Average Rating")
            fig.update_layout(coloraxis_showscale=False)
            plotly_chart(fig, height=500)

    st.markdown("#### Highest-rated restaurants")
    min_votes = st.number_input("Minimum votes for this ranking", min_value=0, value=100, step=25, key="highest_min_votes")
    leaders = data.loc[data["rate"].notna() & data["votes"].ge(min_votes)].nlargest(10, ["rate", "votes"])
    if leaders.empty:
        empty_state(f"No listings have both a numeric rating and at least {min_votes:,} votes in this selection.")
    else:
        leaders = leaders.assign(display_name=leaders["name"].fillna("Unnamed listing"))
        fig = px.bar(leaders.sort_values("rate"), x="rate", y="display_name", orientation="h",
                     range_x=[0, 5], color="rate", color_continuous_scale="YlOrRd",
                     hover_data={"location": True, "votes": ":,", "cuisines": True, "rate": ":.1f"},
                     labels={"rate": "Rating (out of 5)", "display_name": "Restaurant"},
                     title=f"Top Rated Listings (at least {min_votes:,} votes)")
        fig.update_layout(coloraxis_showscale=False)
        plotly_chart(fig, height=440)

    st.markdown("#### Rating versus votes")
    relationship = data.dropna(subset=["rate", "votes"])
    if relationship.empty:
        empty_state("No listings have both a numeric rating and vote count.")
    else:
        # log10(votes + 1) keeps zero-vote listings visible on the log-like axis.
        relationship = relationship.assign(votes_log10=np.log10(relationship["votes"] + 1))
        fig = px.scatter(relationship, x="rate", y="votes_log10", color="location", hover_name="name",
                         hover_data={"rate": ":.1f", "votes": ":,", "cuisines": True},
                         opacity=0.62,
                         labels={"rate": "Rating (out of 5)", "votes_log10": "Votes (log10 of votes + 1)", "location": "Location"},
                         title="Customer Ratings and Vote Counts")
        tick_counts = np.array([0, 1, 10, 100, 1_000, 10_000, 100_000])
        tick_counts = tick_counts[tick_counts <= max(1, int(relationship["votes"].max()))]
        fig.update_yaxes(tickvals=np.log10(tick_counts + 1), ticktext=[f"{value:,}" for value in tick_counts])
        fig.update_layout(legend_title_text="Location")
        plotly_chart(fig, height=520)
        st.caption("The vote axis uses log10(votes + 1), so zero-vote listings remain visible along with lower-vote listings. The chart shows association, not cause and effect.")


def draw_price_analysis(data: pd.DataFrame) -> None:
    st.subheader("Price analysis")
    if data.empty:
        empty_state()
        return
    priced = data.dropna(subset=["approx_cost_for_two_people"])
    left, right = st.columns(2)
    with left:
        st.markdown("#### Cost distribution")
        if priced.empty:
            empty_state("No cost estimates are available for these filters.")
        else:
            fig = px.histogram(priced, x="approx_cost_for_two_people", nbins=35,
                               color_discrete_sequence=[COLORS["gold"]],
                               labels={"approx_cost_for_two_people": "Approximate cost for two (INR)", "count": "Listings"},
                               title="Approximate Cost for Two")
            fig.update_layout(yaxis_title="Restaurant listings", bargap=0.05)
            plotly_chart(fig, height=420)
    with right:
        st.markdown("#### Average cost by location")
        location_cost = (
            priced.dropna(subset=["location"])
            .groupby("location", as_index=False)
            .agg(listings_with_cost=("approx_cost_for_two_people", "count"),
                 average_cost=("approx_cost_for_two_people", "mean"))
        )
        location_cost = location_cost.loc[location_cost["listings_with_cost"] >= 5].nlargest(15, "average_cost")
        if location_cost.empty:
            empty_state("No locations have at least five cost observations in this selection.")
        else:
            fig = px.bar(location_cost.sort_values("average_cost"), x="average_cost", y="location", orientation="h",
                         color="average_cost", color_continuous_scale="OrRd",
                         hover_data={"listings_with_cost": ":,", "average_cost": ":.0f"},
                         labels={"average_cost": "Average cost for two (INR)", "location": "Location", "listings_with_cost": "Listings with cost"},
                         title="Locations with the Highest Average Cost")
            fig.update_layout(coloraxis_showscale=False)
            plotly_chart(fig, height=500)

    st.markdown("#### Cost versus rating")
    cost_rating = data.dropna(subset=["approx_cost_for_two_people", "rate"])
    if cost_rating.empty:
        empty_state("No listings have both a cost estimate and numeric rating.")
    else:
        fig = px.scatter(cost_rating, x="approx_cost_for_two_people", y="rate", color="location",
                         hover_name="name", hover_data={"approx_cost_for_two_people": ":.0f", "rate": ":.1f", "votes": ":,", "cuisines": True},
                         opacity=0.55,
                         labels={"approx_cost_for_two_people": "Approximate cost for two (INR)", "rate": "Rating (out of 5)", "location": "Location"},
                         title="Approximate Cost and Customer Rating")
        fig.update_layout(yaxis_range=[1.5, 5.05], legend_title_text="Location")
        plotly_chart(fig, height=520)

    st.markdown("#### Budget, mid-range, and premium listings")
    banded = data.copy()
    banded["price_band"] = banded["approx_cost_for_two_people"].map(price_band)
    bands = (
        banded.groupby("price_band", as_index=False)
        .agg(listing_count=("_listing_id", "nunique"), rated_listings=("rate", "count"), average_rating=("rate", "mean"))
    )
    order = ["Budget (<= INR 300)", "Mid-range (INR 300-700]", "Premium (> INR 700)", "Unknown"]
    bands["price_band"] = pd.Categorical(bands["price_band"], categories=order, ordered=True)
    bands = bands.sort_values("price_band")
    fig = px.bar(bands, x="price_band", y="listing_count", color="price_band",
                 color_discrete_sequence=[COLORS["green"], COLORS["blue"], COLORS["tomato"], COLORS["gray"]],
                 text="listing_count", hover_data={"rated_listings": ":,", "average_rating": ":.2f"},
                 labels={"price_band": "Approximate price band", "listing_count": "Restaurant listings", "rated_listings": "Rated listings"},
                 title="Listings by Approximate Price Band")
    fig.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig.update_layout(showlegend=False)
    plotly_chart(fig, height=380)


def draw_ordering_analysis(data: pd.DataFrame) -> None:
    st.subheader("Ordering and booking analysis")
    if data.empty:
        empty_state()
        return
    online, booking = st.columns(2)
    with online:
        st.markdown("#### Online ordering availability")
        availability_chart(data, "online_order", "Online Ordering")
    with booking:
        st.markdown("#### Table booking availability")
        availability_chart(data, "book_table", "Table Booking")

    st.markdown("#### Ratings with and without online ordering")
    rating_groups = data.assign(order_status=data["online_order"].fillna("Unknown")).groupby("order_status", as_index=False).agg(
        rated_listings=("rate", "count"), average_rating=("rate", "mean"), listings=("_listing_id", "nunique")
    )
    rating_groups["order_status"] = pd.Categorical(rating_groups["order_status"], categories=["Yes", "No", "Unknown"], ordered=True)
    rating_groups = rating_groups.sort_values("order_status")
    if not rating_groups["rated_listings"].any():
        empty_state("No online-order group has numeric ratings in this selection.")
    else:
        fig = px.bar(rating_groups, x="order_status", y="average_rating", color="order_status",
                     color_discrete_map={"Yes": COLORS["green"], "No": COLORS["tomato"], "Unknown": COLORS["gray"]},
                     range_y=[0, 5], text="average_rating",
                     hover_data={"rated_listings": ":,", "listings": ":,", "average_rating": ":.2f"},
                     labels={"order_status": "Online ordering", "average_rating": "Average rating (out of 5)", "rated_listings": "Rated listings", "listings": "All listings"},
                     title="Average Rating by Online-Ordering Availability")
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(showlegend=False)
        plotly_chart(fig, height=400)
        st.caption("Hover for sample sizes. Ratings are averaged only for listings with a numeric rating; unknown ordering flags are shown separately.")


def main() -> None:
    st.markdown(
        '<div class="hero"><div class="eyebrow">Restaurant intelligence · Bengaluru</div>'
        '<h1>Zomato Restaurant Analytics</h1>'
        '<p>Explore restaurant coverage, customer ratings, cuisine demand, pricing, and digital service availability.</p></div>',
        unsafe_allow_html=True,
    )

    try:
        stat = DATA_PATH.stat()
        source = get_data(str(DATA_PATH), stat.st_mtime_ns, stat.st_size)
    except Exception as exc:  # Display actionable setup issues in the app.
        st.error(f"Could not load the cleaned dataset: {exc}")
        st.info("Confirm that data/zomato_cleaned.csv exists in the project folder.")
        st.stop()

    filtered = render_sidebar(source)
    st.caption(f"Showing **{filtered['_listing_id'].nunique():,}** of **{source['_listing_id'].nunique():,}** listings · counts are listing rows, not deduplicated businesses.")

    overview, locations, cuisines, ratings, prices, operations = st.tabs(
        ["Overview", "Locations", "Cuisines", "Customer ratings", "Price", "Orders & booking"]
    )
    with overview:
        draw_overview(filtered)
    with locations:
        draw_location_analysis(filtered)
    with cuisines:
        draw_cuisine_analysis(filtered)
    with ratings:
        draw_rating_analysis(filtered)
    with prices:
        draw_price_analysis(filtered)
    with operations:
        draw_ordering_analysis(filtered)

    st.divider()
    st.caption("Data source: data/zomato_cleaned.csv · Ratings and costs exclude missing values · Multi-cuisine listings remain one listing in overall counts")


if __name__ == "__main__":
    main()
