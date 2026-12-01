import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Influencer Marketing Optimizer — India",
    page_icon="📊",
    layout="wide",
)

REQUIRED_COLUMNS = [
    "name", "platform", "followers", "avg_likes",
    "avg_comments", "cost_per_post",
]

def sample_dataset():
    """Return illustrative sample data for demonstration."""
    data = {
        "name": [
            "Virat Kohli", "Priyanka Chopra", "Alia Bhatt", "MS Dhoni",
            "Shah Rukh Khan", "Deepika Padukone", "Ranveer Singh",
            "Amitabh Bachchan", "Katrina Kaif", "Sachin Tendulkar",
            "CarryMinati", "Bhuvan Bam", "Ashish Chanchlani",
            "Prajakta Koli", "Kusha Kapila", "BeYouNick",
            "MostlySane", "Sejal Kumar", "Komal Pandey", "Dolly Singh",
        ],
        "platform": [
            "Instagram", "Instagram", "Instagram", "Instagram", "Instagram",
            "Instagram", "Instagram", "Instagram", "Instagram", "Instagram",
            "YouTube", "YouTube", "YouTube", "YouTube", "Instagram",
            "YouTube", "YouTube", "Instagram", "Instagram", "Instagram",
        ],
        "followers": [
            265_000_000, 90_000_000, 85_000_000, 40_000_000, 45_000_000,
            75_000_000, 45_000_000, 35_000_000, 70_000_000, 38_000_000,
            40_000_000, 25_000_000, 28_000_000, 7_000_000, 5_000_000,
            3_000_000, 6_000_000, 2_000_000, 1_500_000, 1_000_000,
        ],
        "avg_likes": [
            5_000_000, 2_500_000, 2_200_000, 1_200_000, 1_800_000,
            2_000_000, 1_700_000, 900_000, 1_500_000, 1_000_000,
            2_000_000, 1_100_000, 1_200_000, 400_000, 300_000,
            250_000, 380_000, 180_000, 150_000, 100_000,
        ],
        "avg_comments": [
            50_000, 20_000, 18_000, 12_000, 15_000, 18_000, 14_000,
            10_000, 12_000, 9_000, 15_000, 8_000, 9_000, 5_000,
            4_000, 3_500, 4_800, 2_500, 2_000, 1_500,
        ],
        "cost_per_post": [
            80_000, 50_000, 45_000, 35_000, 40_000, 60_000, 38_000,
            30_000, 42_000, 28_000, 25_000, 18_000, 20_000, 12_000,
            10_000, 8_000, 11_000, 6_000, 5_000, 4_000,
        ],
    }
    return pd.DataFrame(data)


def prepare_dataset(raw_df, comment_weight, reach_factor,
                    conversion_rate, value_per_conversion):
    """Normalize columns and calculate illustrative campaign metrics."""
    df = raw_df.copy()
    df.columns = [str(col).strip().lower() for col in df.columns]

    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            if col == "name":
                df[col] = [f"creator_{i + 1}" for i in range(len(df))]
            elif col == "platform":
                df[col] = "unknown"
            else:
                df[col] = 0

    for col in ["followers", "avg_likes", "avg_comments", "cost_per_post"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).clip(lower=0)

    df["name"] = df["name"].fillna("Unknown creator").astype(str)
    df["platform"] = df["platform"].fillna("unknown").astype(str)

    # Engagement rate is a simplified weighted engagement proxy.
    df["engagement_rate"] = np.where(
        df["followers"] > 0,
        (df["avg_likes"] + comment_weight * df["avg_comments"])
        / df["followers"],
        0.0,
    )

    df["estimated_reach"] = df["followers"] * reach_factor
    df["expected_conversions"] = (
        df["estimated_reach"]
        * df["engagement_rate"]
        * conversion_rate
    )
    df["expected_value"] = df["expected_conversions"] * value_per_conversion
    df["roi_ratio"] = np.where(
        df["cost_per_post"] > 0,
        (df["expected_value"] - df["cost_per_post"])
        / df["cost_per_post"],
        np.nan,
    )
    df["conversions_per_rupee"] = np.where(
        df["cost_per_post"] > 0,
        df["expected_conversions"] / df["cost_per_post"],
        0.0,
    )
    return df


def greedy_select(df, budget):
    """Select creators by conversions per rupee without exceeding budget."""
    ordered = df.sort_values(
        "conversions_per_rupee", ascending=False
    )
    selected_rows = []
    spent = 0.0

    for _, row in ordered.iterrows():
        cost = float(row["cost_per_post"])
        if cost > 0 and spent + cost <= budget:
            selected_rows.append(row)
            spent += cost

    selected = (
        pd.DataFrame(selected_rows, columns=df.columns)
        if selected_rows
        else df.iloc[0:0].copy()
    )
    return selected, spent


st.title("AI-Powered Influencer Marketing Optimizer — India")
st.write(
    "Explore influencer campaign metrics, adjust assumptions, and "
    "generate a budget-constrained creator shortlist."
)

with st.sidebar:
    st.header("Settings & Inputs")
    uploaded_file = st.file_uploader(
        "Upload influencer CSV (optional)", type=["csv"]
    )
    comment_weight = st.slider(
        "Comment weight (relative to one like)", 1, 10, 4
    )
    reach_factor = st.slider(
        "Estimated reach as a fraction of followers",
        0.005, 0.10, 0.02, step=0.005,
    )
    conversion_rate = st.slider(
        "Conversion rate of estimated engaged audience",
        0.001, 0.20, 0.02, step=0.001,
    )
    value_per_conversion = st.number_input(
        "Value per conversion (₹)", min_value=0.0,
        value=100.0, step=10.0,
    )
    budget = st.number_input(
        "Campaign budget (₹)", min_value=0.0,
        value=500_000.0, step=1_000.0,
    )
    st.caption(
        "Expected CSV columns: name, platform, followers, avg_likes, "
        "avg_comments, cost_per_post. Column names are case-insensitive."
    )

if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file)
        st.success("Uploaded dataset loaded.")
    except Exception as exc:
        st.error(f"Could not read the uploaded CSV: {exc}")
        raw_df = sample_dataset()
else:
    raw_df = sample_dataset()
    st.info(
        "Using illustrative sample influencer data. Upload your own CSV "
        "to analyze a different dataset."
    )

if raw_df.empty:
    st.warning("The selected dataset is empty. Please upload a non-empty CSV.")
    st.stop()

df = prepare_dataset(
    raw_df, comment_weight, reach_factor,
    conversion_rate, value_per_conversion,
)
selected_df, spent = greedy_select(df, budget)

total_conversions = (
    selected_df["expected_conversions"].sum()
    if not selected_df.empty else 0
)

metric_cols = st.columns(4)
metric_cols[0].metric("Total creators", f"{len(df):,}")
metric_cols[1].metric("Campaign budget", f"₹{budget:,.0f}")
metric_cols[2].metric("Recommended spend", f"₹{spent:,.0f}")
metric_cols[3].metric("Expected conversions", f"{total_conversions:,.0f}")

with st.expander("View dataset and calculated metrics"):
    display_cols = [
        "name", "platform", "followers", "avg_likes", "avg_comments",
        "cost_per_post", "engagement_rate", "estimated_reach",
        "expected_conversions", "expected_value", "roi_ratio",
    ]
    st.dataframe(
        df[display_cols].sort_values(
            "roi_ratio", ascending=False, na_position="last"
        ),
        use_container_width=True,
    )

st.subheader("Recommended influencers within budget")
if selected_df.empty:
    st.info("No creators fit the current budget and input assumptions.")
else:
    card_cols = st.columns(3)
    for index, (_, row) in enumerate(selected_df.reset_index(drop=True).iterrows()):
        with card_cols[index % 3]:
            st.markdown(f"**{row['name']}**")
            st.write(f"Platform: {row['platform']}")
            st.write(f"Followers: {row['followers']:,.0f}")
            st.write(f"Cost per post: ₹{row['cost_per_post']:,.0f}")
            st.write(f"Engagement rate: {row['engagement_rate']:.2%}")
            st.write(f"Expected conversions: {row['expected_conversions']:,.1f}")
            st.write(f"Expected value: ₹{row['expected_value']:,.0f}")
            if pd.notna(row["roi_ratio"]):
                st.write(f"Estimated ROI: {row['roi_ratio']:.2%}")
            else:
                st.write("Estimated ROI: N/A")

st.subheader("Visualizations")
top_n_max = max(5, min(30, len(df)))
top_n_default = min(10, top_n_max)
top_n = st.slider(
    "Creators to show in ROI chart",
    min_value=1, max_value=top_n_max, value=top_n_default,
)
chart_df = df.sort_values(
    "roi_ratio", ascending=False, na_position="last"
).head(top_n)

fig_roi = px.bar(
    chart_df, x="name", y="roi_ratio",
    hover_data=["followers", "cost_per_post", "expected_conversions"],
    labels={"roi_ratio": "Estimated ROI (ratio)", "name": "Creator"},
    title="Creators ranked by estimated ROI",
)
st.plotly_chart(fig_roi, use_container_width=True)

fig_scatter = px.scatter(
    df, x="followers", y="engagement_rate",
    size="expected_conversions", color="roi_ratio",
    hover_data=["name", "platform", "cost_per_post"],
    labels={
        "engagement_rate": "Weighted engagement rate",
        "followers": "Followers",
        "roi_ratio": "Estimated ROI",
    },
    title="Audience size vs. weighted engagement",
)
fig_scatter.update_xaxes(type="log")
st.plotly_chart(fig_scatter, use_container_width=True)

if not selected_df.empty:
    pie_metric = st.selectbox(
        "Budget allocation chart metric",
        ["cost_per_post", "expected_value"],
    )
    fig_pie = px.pie(
        selected_df, names="name", values=pie_metric,
        title=f"Selected creators: {pie_metric.replace('_', ' ').title()}",
    )
    st.plotly_chart(fig_pie, use_container_width=True)

st.subheader("Download results")
if not selected_df.empty:
    st.download_button(
        "Download selected influencers (CSV)",
        selected_df.to_csv(index=False).encode("utf-8"),
        file_name="selected_influencers.csv",
        mime="text/csv",
    )

st.download_button(
    "Download full computed dataset (CSV)",
    df.to_csv(index=False).encode("utf-8"),
    file_name="influencers_computed.csv",
    mime="text/csv",
)

st.caption(
    "Demo note: reach, engagement, conversion, and monetary-value formulas "
    "are simplified assumptions. The sample creator metrics and costs are "
    "illustrative, not verified current market data. Selection uses a greedy "
    "heuristic rather than a trained machine-learning model."
)
