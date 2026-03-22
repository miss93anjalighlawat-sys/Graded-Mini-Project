# -----------------------------------------------
# analysis_ui.py
# Part B - Retail Transaction Analysis UI
# Author: Anjali Singh
# -----------------------------------------------

import streamlit as st
import pandas as pd
import matplotlib
matplotlib.use('Agg')          # non-interactive backend required for Streamlit
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from part_b import analysis


# ── cache data so it loads only once ─────────────────────────────────────────
@st.cache_data
def load_data_cached(path):
    try:
        df = pd.read_csv(path)
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
            df['Year'] = df['Date'].dt.year
            df['Month'] = df['Date'].dt.month
            df['DaysOfWeek'] = df['Date'].dt.day_name()
        # Add Season column if not already present in CSV
        if 'Season' not in df.columns and 'Month' in df.columns:
            df['Season'] = df['Month'].apply(
                lambda x: 'Winter' if x in [12, 1, 2]
                else ('Spring' if x in [3, 4, 5]
                else ('Summer' if x in [6, 7, 8] else 'Fall'))
            )
        # Fill missing promotions
        if 'Promotion' in df.columns:
            df['Promotion'] = df['Promotion'].fillna('No Promotion')
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None


# ── reusable styled metric card ───────────────────────────────────────────────
def metric_card(col, label, value, bg, icon):
    col.markdown(
        f"""
        <div style="
            background:{bg};
            border-radius:12px;
            padding:16px 20px;
            text-align:center;
            height:100px;
            display:flex;
            flex-direction:column;
            justify-content:center;
        ">
            <div style="font-size:22px">{icon}</div>
            <div style="font-size:20px;font-weight:700;color:#1B2A3B">{value}</div>
            <div style="font-size:12px;color:#555;margin-top:2px">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ── styled dataframe ──────────────────────────────────────────────────────────
def styled_table(df):
    st.dataframe(
        df.style.background_gradient(cmap="Blues", axis=0),
        use_container_width=True,
        hide_index=True
    )


# ── main entry point called by app.py ─────────────────────────────────────────
def main():

    st.title("🛒 Retail Transaction Insights")
    st.caption("Part B — 1 million transactions | 2020–2024 | IIT Madras Pravartak")
    st.markdown("---")

    # ── load data ─────────────────────────────────────────────────────────────
    csv_path = os.path.join(
        os.path.dirname(__file__), "..", "part_b", "Retail_Transactions_Dataset.csv"
    )

    with st.spinner("⏳ Loading dataset — this takes a few seconds..."):
        df = load_data_cached(csv_path)

    if df is None:
        st.error("Could not load the dataset. Check the CSV path.")
        return

    # ── SIDEBAR FILTERS ───────────────────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.header("🔧 Filters")

    all_years   = sorted(df["Year"].unique())
    all_seasons = sorted(df["Season"].unique())
    all_cities  = sorted(df["City"].unique())

    sel_years = st.sidebar.multiselect(
        "📅 Year", all_years, default=all_years
    )
    sel_seasons = st.sidebar.multiselect(
        "🌦 Season", all_seasons, default=all_seasons
    )
    sel_cities = st.sidebar.multiselect(
        "🏙 City", all_cities, default=all_cities
    )

    # apply filters
    df_f = df[
        df["Year"].isin(sel_years) &
        df["Season"].isin(sel_seasons) &
        df["City"].isin(sel_cities)
    ]

    if df_f.empty:
        st.warning("No data matches the selected filters. Adjust sidebar filters.")
        return

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Showing **{len(df_f):,}** of **{len(df):,}** rows")

    # ── TOP METRIC CARDS ──────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    metric_card(c1, "Total Transactions", f"{len(df_f):,}",       "#E1F5EE", "🧾")
    metric_card(c2, "Unique Customers",   f"{df_f['Customer_Name'].nunique():,}", "#EAF3DE", "👥")
    metric_card(c3, "Total Revenue",      f"${df_f['Total_Cost'].sum()/1e6:.1f}M", "#E6F1FB", "💰")
    metric_card(c4, "Avg Spend / Txn",    f"${df_f['Total_Cost'].mean():.2f}",    "#FAEEDA", "📊")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── TABS ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Exploration",
        "👤 Customer Behaviour",
        "🎟️ Promotions",
        "🌦️ Seasonality",
        "📈 Dashboard"
    ])

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 1 — BASIC EXPLORATION
    # ─────────────────────────────────────────────────────────────────────────
    with tab1:
        st.subheader("📊 Basic Exploration")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🏙️ Top 10 Cities by Transactions")
            top_cities = (
                df_f["City"].value_counts()
                .head(10)
                .reset_index()
                .rename(columns={"count": "Transactions"})
            )
            styled_table(top_cities)

        with col2:
            st.markdown("#### 🛍️ Top 5 Products Sold")
            all_prods = (
                df_f["Product"]
                .str.strip("[]")
                .str.replace("'", "")
                .str.split(",")
                .explode()
                .str.strip()
            )
            top5 = (
                all_prods.value_counts()
                .head(5)
                .reset_index()
                .rename(columns={"Product": "Product", "count": "Count"})
            )
            styled_table(top5)

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 2 — CUSTOMER BEHAVIOUR
    # ─────────────────────────────────────────────────────────────────────────
    with tab2:
        st.subheader("👤 Customer Behaviour Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 💳 Average Spend by Category")
            avg_spend = (
                df_f.groupby("Customer_Category")["Total_Cost"]
                .mean()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"Total_Cost": "Avg Spend ($)"})
            )
            avg_spend["Avg Spend ($)"] = avg_spend["Avg Spend ($)"].round(2)
            styled_table(avg_spend)

        with col2:
            st.markdown("#### 🏪 Avg Items per Store Type")
            avg_items = (
                df_f.groupby("Store_Type")["Total_Items"]
                .mean()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"Total_Items": "Avg Items"})
            )
            avg_items["Avg Items"] = avg_items["Avg Items"].round(2)
            styled_table(avg_items)

        st.markdown("---")
        st.markdown("#### 💳 Payment Method Preference by Category")
        pay_pref = (
            df_f.groupby(["Customer_Category", "Payment_Method"])
            .size()
            .unstack(fill_value=0)
        )
        st.dataframe(
            pay_pref.style.background_gradient(cmap="Greens", axis=1),
            use_container_width=True
        )

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 3 — PROMOTIONS
    # ─────────────────────────────────────────────────────────────────────────
    with tab3:
        st.subheader("🎟️ Promotion & Discount Impact")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🏷️ Discount vs No Discount")
            disc = (
                df_f.groupby("Discount_Applied")["Total_Cost"]
                .mean()
                .reset_index()
            )
            disc["Discount_Applied"] = disc["Discount_Applied"].map(
                {True: "✅ Discount Applied", False: "❌ No Discount"}
            )
            disc.columns = ["Type", "Avg Cost ($)"]
            disc["Avg Cost ($)"] = disc["Avg Cost ($)"].round(2)
            styled_table(disc)

            fig, ax = plt.subplots(figsize=(5, 3))
            colors = ["#1D9E75", "#EF7B45"]
            ax.bar(disc["Type"], disc["Avg Cost ($)"], color=colors,
                   edgecolor="white", width=0.4)
            for i, (_, row) in enumerate(disc.iterrows()):
                ax.text(i, row["Avg Cost ($)"] + 0.2,
                        f"${row['Avg Cost ($)']:.2f}",
                        ha="center", fontsize=10, fontweight="bold")
            ax.set_ylabel("Avg Cost ($)")
            ax.spines[["top", "right"]].set_visible(False)
            ax.set_ylim(0, disc["Avg Cost ($)"].max() * 1.2)
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()

        with col2:
            st.markdown("#### 🎯 Avg Items by Promotion Type")
            promo = (
                df_f.groupby("Promotion")["Total_Items"]
                .mean()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"Total_Items": "Avg Items"})
            )
            promo["Avg Items"] = promo["Avg Items"].round(2)
            styled_table(promo)

            st.markdown("#### 💵 Avg Cost by Promotion Type")
            promo_cost = (
                df_f.groupby("Promotion")["Total_Cost"]
                .mean()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"Total_Cost": "Avg Cost ($)"})
            )
            promo_cost["Avg Cost ($)"] = promo_cost["Avg Cost ($)"].round(2)
            styled_table(promo_cost)

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 4 — SEASONALITY
    # ─────────────────────────────────────────────────────────────────────────
    with tab4:
        st.subheader("🌦️ Seasonality Trends")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 📅 Total Revenue by Season")
            s_rev = (
                df_f.groupby("Season")["Total_Cost"]
                .sum()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"Total_Cost": "Total Revenue ($)"})
            )
            s_rev["Total Revenue ($)"] = s_rev["Total Revenue ($)"].round(2)
            styled_table(s_rev)

        with col2:
            st.markdown("#### 💸 Avg Spend per Season")
            s_avg = (
                df_f.groupby("Season")["Total_Cost"]
                .mean()
                .sort_values(ascending=False)
                .reset_index()
                .rename(columns={"Total_Cost": "Avg Spend ($)"})
            )
            s_avg["Avg Spend ($)"] = s_avg["Avg Spend ($)"].round(2)
            styled_table(s_avg)

        st.markdown("---")
        st.markdown("#### 🏪 Revenue by Season and Store Type")
        season_store = (
            df_f.groupby(["Season", "Store_Type"])["Total_Cost"]
            .sum()
            .unstack(fill_value=0)
            .round(2)
        )
        st.dataframe(
            season_store.style.background_gradient(cmap="OrRd", axis=1),
            use_container_width=True
        )

        st.markdown("---")
        st.markdown("#### 📊 Avg Spend per Season Chart")
        season_order = ["Spring", "Summer", "Fall", "Winter"]
        s_plot = s_avg.set_index("Avg Spend ($)") if "Avg Spend ($)" in s_avg.columns else s_avg
        s_sorted = s_avg.copy()
        s_sorted["Season"] = pd.Categorical(
            s_sorted["Season"], categories=season_order, ordered=True
        )
        s_sorted = s_sorted.sort_values("Season")
        fig, ax = plt.subplots(figsize=(8, 4))
        season_colors = ["#5DCAA5", "#EF9F27", "#D85A30", "#378ADD"]
        bars = ax.bar(
            s_sorted["Season"], s_sorted["Avg Spend ($)"],
            color=season_colors, edgecolor="white", width=0.5
        )
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.1,
                    f"${h:.2f}", ha="center", fontsize=10, fontweight="bold")
        ax.set_ylabel("Avg Spend ($)")
        ax.set_title("Average Transaction Spend by Season")
        ax.set_ylim(0, s_sorted["Avg Spend ($)"].max() * 1.15)
        ax.spines[["top", "right"]].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 5 — DASHBOARD (Task 6)
    # ─────────────────────────────────────────────────────────────────────────
    with tab5:
        st.subheader("📈 Visualisation Dashboard")

        # Chart 1 - city bar chart
        st.markdown("#### 🏙️ Transactions per City")
        city_counts = df_f["City"].value_counts().head(10).sort_values()
        fig1, ax1 = plt.subplots(figsize=(11, 6))
        bar_colors = sns.color_palette("tab10", len(city_counts))
        bars = ax1.barh(
            city_counts.index, city_counts.values,
            color=bar_colors, edgecolor="white", height=0.6
        )
        # annotate each bar with its exact count
        for bar in bars:
            w = bar.get_width()
            ax1.text(
                w + city_counts.values.max() * 0.005,
                bar.get_y() + bar.get_height() / 2,
                f"{int(w):,}",
                va="center", ha="left", fontsize=9, fontweight="bold"
            )
        ax1.set_xlabel("Number of Transactions", fontsize=11)
        ax1.set_title("Transactions per City", fontsize=13, fontweight="bold")
        ax1.xaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"{int(x):,}")
        )
        ax1.set_xlim(0, city_counts.values.max() * 1.15)
        ax1.spines[["top", "right"]].set_visible(False)
        ax1.tick_params(axis="y", labelsize=10)
        plt.tight_layout()
        st.pyplot(fig1)
        plt.close()

        st.markdown("---")

        # Chart 2 - payment donut chart
        st.markdown("#### 💳 Payment Method Distribution")
        pay_counts = df_f["Payment_Method"].value_counts()
        fig2, ax2 = plt.subplots(figsize=(7, 7))
        wedges, texts, autotexts = ax2.pie(
            pay_counts,
            labels=pay_counts.index,
            autopct="%1.1f%%",
            colors=["#534AB7", "#1D9E75", "#EF9F27", "#D85A30"],
            startangle=140,
            wedgeprops={"edgecolor": "white", "linewidth": 2}
        )
        # make it a donut
        centre = plt.Circle((0, 0), 0.55, fc="white")
        ax2.add_artist(centre)
        ax2.set_title("Payment Method Distribution")
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()

        st.markdown("---")

        # Chart 3 - monthly revenue trend
        st.markdown("#### 📅 Monthly Revenue Trend by Year")
        monthly = (
            df_f.groupby(["Year", "Month"])["Total_Cost"]
            .sum()
            .reset_index()
        )
        monthly["Period"] = pd.to_datetime(
            monthly[["Year", "Month"]].assign(day=1)
        )
        fig3, ax3 = plt.subplots(figsize=(12, 5))
        palette = ["#534AB7", "#1D9E75", "#EF9F27", "#D85A30", "#185FA5"]
        for i, (year, grp) in enumerate(monthly.groupby("Year")):
            ax3.plot(
                grp["Period"], grp["Total_Cost"] / 1e6,
                marker="o", markersize=4,
                label=str(year),
                linewidth=2,
                color=palette[i % len(palette)]
            )
        ax3.set_ylabel("Revenue ($ millions)")
        ax3.set_title("Monthly Revenue Trends by Year")
        ax3.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"${x:.1f}M")
        )
        ax3.legend(title="Year", loc="upper left")
        ax3.spines[["top", "right"]].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close()

        st.markdown("---")

        # Chart 4 - heatmap season x customer category
        st.markdown("#### 🗺️ Revenue Heatmap: Season × Customer Category")
        heat = (
            df_f.groupby(["Season", "Customer_Category"])["Total_Cost"]
            .sum()
            .unstack(fill_value=0)
        )
        fig4, ax4 = plt.subplots(figsize=(12, 5))
        sns.heatmap(
            heat / 1e6,
            annot=True, fmt=".1f",
            cmap="YlOrRd",
            linewidths=0.5,
            ax=ax4,
            cbar_kws={"label": "Revenue ($ millions)"}
        )
        ax4.set_title("Revenue by Season and Customer Category ($ millions)")
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close()

        st.markdown("---")
        st.markdown("#### 📝 Key Insights")
        insights = [
            "🏆 Revenue is nearly equal across all seasons — less than 2% variance.",
            "🎯 BOGO promotions drive the highest average basket size.",
            "💡 Discounted transactions have slightly higher avg cost than non-discounted.",
            "💳 All 4 payment methods used equally — no dominant preference.",
            "🏪 Warehouse Club generates the highest revenue across all seasons.",
            "📈 Revenue shows steady year-on-year growth from 2020 to 2024.",
        ]
        for ins in insights:
            st.markdown(f"- {ins}")


# allow running directly for testing
def show():
    main()


if __name__ == "__main__":
    main()
