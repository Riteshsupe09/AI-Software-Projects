# AI-Powered Influencer Marketing Optimizer

An interactive Streamlit application that analyzes influencer metrics and recommends a set of creators under a user-defined campaign budget.

## Features
- Upload a custom influencer CSV or use the included illustrative dataset.
- Calculate a weighted engagement proxy, estimated reach, expected conversions, expected value, and estimated ROI.
- Rank creators by estimated conversions per rupee.
- Select creators using a greedy budget-constrained heuristic.
- Explore ROI, engagement, and allocation charts.
- Download selected creators and the full computed dataset as CSV files.

## Technology stack
Python, Streamlit, Pandas, NumPy, Plotly.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Input CSV format
The application expects these columns (column names are case-insensitive):

`name, platform, followers, avg_likes, avg_comments, cost_per_post`

A sample CSV is available at `data/sample_influencers.csv`.

## Methodology and limitations
- Weighted engagement proxy = (average likes + comment weight × average comments) / followers.
- Estimated reach = followers × reach factor.
- Expected conversions = estimated reach × weighted engagement proxy × conversion-rate assumption.
- Expected value = expected conversions × value per conversion.
- Estimated ROI = (expected value − cost per post) / cost per post.
- The selection routine sorts creators by expected conversions per rupee and adds each creator if their cost fits the remaining budget.

This is a greedy heuristic, not a globally optimal knapsack solver and not a trained AI/ML model. The conversion and value calculations are simplified assumptions for demonstration. Sample influencer metrics and costs are illustrative and should not be treated as verified current data.

## Future improvements
- Validate input ranges and support campaign-specific metrics.
- Compare greedy selection with an exact optimization algorithm.
- Add platform-specific reach and conversion assumptions.
- Add unit tests and data provenance for real campaign datasets.
