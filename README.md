# 📊 Executive BI Dashboard

Interactive retail-sales dashboard built with **Streamlit + Plotly + pandas**.
It lets an executive slice performance by date, region, category and customer segment, and surfaces an automated insight about what is driving (or hurting) profit.

🔗 **Live app:** https://executive-bi-dashboar-l9z5b3khyav2xuzhvlyxzh.streamlit.app/

## Screenshots

| Overview & KPIs | Comparison | Relationship & Drilldown |
|---|---|---|
| ![overview](assets/overview.png) | ![comparison](assets/comparison.png) | ![drilldown](assets/drilldown.png) |

*(Take the screenshots from the running app and save them in `assets/` with these names.)*

## Features

- **Dataset:** `data/retail_sales.csv` (6,000 orders, 2023–2025), loaded via a relative path and `@st.cache_data`.
- **3 sidebar filters** (date range, region, category) **+ customer segment**, with empty-state handling.
- **5 KPI cards** with deltas vs the previous period or vs a target (Sales, Profit, Margin, Orders, Avg Discount).
- **Interactive Plotly visuals:** monthly trend, region and sub-category comparison, discount-vs-margin relationship with trendline, and a category treemap drilldown.
- **Automated insight callout** that rewrites itself for the current filter selection.
- **Filtered CSV download.**
- Custom dark theme in `.streamlit/config.toml`.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

(macOS/Linux: `source .venv/bin/activate` instead of the Activate.ps1 line.)

## Project structure

```
├── app.py                 # Streamlit UI
├── utils.py               # filtering, KPI and insight logic (pure pandas)
├── data/retail_sales.csv  # dataset
├── .streamlit/config.toml # theme
├── requirements.txt
└── .gitignore
```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. Go to https://share.streamlit.io → **New app**.
3. Choose the repo, branch `main`, main file `app.py` → **Deploy**.
4. Paste the resulting URL into the "Live app" line above.

## Business recommendations

1. **Cap discounts at 20–25%.** Orders discounted 30% or more lose money (**-16.8% margin**, about -$158K in total), while the rest earn **11.4%**. Require manager approval above the cap.
2. **Fix or reprice Furniture.** Furniture is ~39% of sales but has negative profit (about -$43K); Furnishings, Bookcases, Tables and Chairs are all below zero. Renegotiate supplier costs, raise prices, and stop discounting this category.
3. **Double down on Technology and the West region.** Technology earns ~14% margin on Phones, Accessories, Machines and Copiers, and West is the largest region by sales and profit. Shift marketing budget there and plan inventory for the **Nov–Dec peak** (about 35% above the average month).

## Data note

The dataset in `data/` is a retail dataset in the style of the Superstore data. Replace `data/retail_sales.csv` with your own Kaggle / Maven file if your course requires a specific one. Keep these columns, or edit the names in `app.py` and `utils.py`: `order_id, order_date, customer_id, segment, region, category, sub_category, ship_mode, quantity, discount, sales, profit`.
