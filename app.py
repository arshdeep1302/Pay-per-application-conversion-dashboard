import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------
st.set_page_config(
    page_title="Pay-per-Application Dashboard",
    layout="wide"
)

st.title("📊 Pay-per-Application Conversion Dashboard")
st.markdown("### Task 7 - Conversion Baseline")

# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------
@st.cache_data
def load_data():

    df = pd.read_csv(
    "data/2019-Nov.csv"
).sample(
    500000,
    random_state=42
)

    df["event_time"] = pd.to_datetime(
        df["event_time"]
    )

    return df

# Load dataset
df = load_data()

# --------------------
# SIDEBAR FILTERS
# --------------------

st.sidebar.header("Filters")

brands = sorted(
    df["brand"]
    .dropna()
    .astype(str)
    .unique()
)

selected_brands = st.sidebar.multiselect(
    "Select Brand",
    brands
)

if selected_brands:
    df = df[
        df["brand"].isin(
            selected_brands
        )
    ]

categories = sorted(
    df["category_code"]
    .dropna()
    .astype(str)
    .unique()
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories
)

if selected_categories:
    df = df[
        df["category_code"].isin(
            selected_categories
        )
    ]

# ---------------------------------------------------
# METRICS
# ---------------------------------------------------

view_users = (
    df[df["event_type"] == "view"]["user_id"]
    .nunique()
)

cart_users = (
    df[df["event_type"] == "cart"]["user_id"]
    .nunique()
)

purchase_users = (
    df[df["event_type"] == "purchase"]["user_id"]
    .nunique()
)

# Ensure funnel consistency
cart_users = min(cart_users, view_users)
purchase_users = min(purchase_users, cart_users)

visitors = view_users

apply_ctr = round(
    (cart_users / view_users) * 100,
    2
) if view_users else 0

payment_conversion = round(
    (purchase_users / cart_users) * 100,
    2
) if cart_users else 0

final_conversion = round(
    (purchase_users / view_users) * 100,
    2
) if view_users else 0

revenue = round(
    df[
        df["event_type"] == "purchase"
    ]["price"].sum(),
    2
)

avg_order = round(
    df[
        df["event_type"] == "purchase"
    ]["price"].mean(),
    2
)

views = view_users
carts = cart_users
purchases = purchase_users

# ---------------------------------------------------
# KPI CARDS
# ---------------------------------------------------
st.subheader("Key Metrics")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Visitors",
    f"{visitors:,}"
)

c2.metric(
    "Views",
    f"{views:,}"
)

c3.metric(
    "Purchases",
    f"{purchases:,}"
)

c4.metric(
    "Revenue",
    f"${revenue:,.2f}"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Apply CTR",
    f"{apply_ctr}%"
)

c6.metric(
    "Payment Conversion",
    f"{payment_conversion}%"
)

c7.metric(
    "Final Conversion",
    f"{final_conversion}%"
)

c8.metric(
    "Avg Order Value",
    f"${avg_order}"
)

# ---------------------------------------------------
# FUNNEL
# ---------------------------------------------------

st.subheader("Conversion Funnel")

funnel_df = pd.DataFrame({
    "Stage": [
        "Job Viewed",
        "Apply Clicked",
        "Payment Success"
    ],
    "Users": [
        views,
        carts,
        purchases
    ]
})

fig = px.funnel(
    funnel_df,
    x="Users",
    y="Stage"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------------------------
# DROP OFF ANALYSIS
# ---------------------------------------------------

st.subheader("Funnel Drop-Off Analysis")

drop_view_cart = round(
    ((views - carts) / views) * 100,
    2
) if views else 0

drop_cart_purchase = round(
    ((carts - purchases) / carts) * 100,
    2
) if carts else 0

drop_df = pd.DataFrame({
    "Stage": [
        "View → Cart",
        "Cart → Purchase"
    ],
    "Drop Off %": [
        drop_view_cart,
        drop_cart_purchase
    ]
})

st.dataframe(
    drop_df,
    use_container_width=True
)

# ---------------------------------------------------
# EVENT DISTRIBUTION
# ---------------------------------------------------
st.subheader("Event Distribution")

events = (
    df["event_type"]
    .value_counts()
    .reset_index()
)

events.columns = [
    "Event",
    "Count"
]

fig = px.bar(
    events,
    x="Event",
    y="Count",
    title="Event Counts"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------------------------
# DAILY TREND
# ---------------------------------------------------
st.subheader("Daily Activity Trend")

df["date"] = (
    df["event_time"]
    .dt.date
)

daily = (
    df.groupby("date")
    .size()
    .reset_index(name="Events")
)

fig = px.line(
    daily,
    x="date",
    y="Events",
    markers=True
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------------------------
# REVENUE TREND
# ---------------------------------------------------
st.subheader("Revenue Trend")

purchase_df = df[
    df["event_type"] == "purchase"
].copy()

purchase_df["date"] = (
    purchase_df["event_time"]
    .dt.date
)

rev_daily = (
    purchase_df
    .groupby("date")["price"]
    .sum()
    .reset_index()
)

fig = px.line(
    rev_daily,
    x="date",
    y="price",
    markers=True
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------------------------
# TOP CATEGORIES
# ---------------------------------------------------
st.subheader("Top Categories")

cat_df = (
    purchase_df
    .groupby("category_code")
    ["price"]
    .sum()
    .reset_index()
    .sort_values(
        "price",
        ascending=False
    )
    .head(10)
)

fig = px.bar(
    cat_df,
    x="price",
    y="category_code",
    orientation="h"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------------------------
# TOP BRANDS
# ---------------------------------------------------
st.subheader("Top Brands")

brand_df = (
    purchase_df
    .groupby("brand")
    ["price"]
    .sum()
    .reset_index()
    .sort_values(
        "price",
        ascending=False
    )
    .head(10)
)

fig = px.bar(
    brand_df,
    x="price",
    y="brand",
    orientation="h"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------------------------
# PAYMENT ANALYSIS
# ---------------------------------------------------
st.subheader("Payment Success Analysis")

payment_df = pd.DataFrame({
    "Status": [
        "Purchase",
        "Abandoned Cart"
    ],
    "Count": [
        purchases,
        max(
            carts - purchases,
            0
        )
    ]
})

fig = px.pie(
    payment_df,
    names="Status",
    values="Count"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------------------------------
# DATA QUALITY
# ---------------------------------------------------
st.subheader("Data Quality Checks")

quality = pd.DataFrame({
    "Metric": [
        "Null Values",
        "Duplicate Rows",
        "Missing Brands",
        "Negative Prices",
        "Latest Event"
    ],
    "Value": [
        int(
            df.isnull()
            .sum()
            .sum()
        ),
        int(
            df.duplicated()
            .sum()
        ),
        int(
            df["brand"]
            .isnull()
            .sum()
        ),
        int(
            (
                df["price"] < 0
            ).sum()
        ),
        str(
            df["event_time"]
            .max()
        )
    ]
})

st.dataframe(
    quality,
    use_container_width=True
)

# ---------------------------------------------------
# INSIGHTS
# ---------------------------------------------------

st.subheader("Conversion Insights")

st.info(
    f"""
    • Unique Visitors: {views:,}

    • Users Added To Cart: {carts:,}

    • Purchasing Users: {purchases:,}

    • Apply CTR: {apply_ctr}%

    • Payment Conversion: {payment_conversion}%

    • Final Conversion: {final_conversion}%

    • Total Revenue: ${revenue:,.2f}

    • Largest Drop-Off: {drop_view_cart}%
    """
)

# ---------------------------------------------------
# RAW DATA
# ---------------------------------------------------
with st.expander("View Raw Dataset"):
    st.dataframe(
        df.head(500),
        use_container_width=True
    )