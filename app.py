
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import io

# 1. PAGE CONFIGURATION

st.set_page_config(
    page_title="Financial Intelligence Dashboard",
    page_icon="💰",
    layout="wide"
)
# DASHBOARD DESIGN

st.markdown("""
<style>

/* Main dashboard spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

/* Main heading */
h1 {
    font-size: 36px !important;
    font-weight: 700 !important;
    letter-spacing: -1px;
}

/* Section headings */
h2, h3 {
    font-weight: 600 !important;
}

/* Financial metric cards */
[data-testid="stMetric"] {
    background-color: #202936;
    border: 1px solid #344256;
    padding: 20px;
    border-radius: 12px;
}

/* Metric labels */
[data-testid="stMetricLabel"] {
    color: #B8C7D9;
    font-size: 14px;
}

/* Metric values */
[data-testid="stMetricValue"] {
    font-size: 28px;
    font-weight: 700;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #151D29;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border-radius: 10px;
}

/* Horizontal separators */
hr {
    border-color: #344256;
}

</style>
""", unsafe_allow_html=True)

def style_chart(ax, title, xlabel, ylabel):

    ax.set_title(
        title,
        fontsize=14,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.3
    )

    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

# 2. LOAD AND CLEAN DATA

df = pd.read_csv("data/transactions.csv")

df["date"] = pd.to_datetime(df["date"])
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

df["type"] = (
    df["type"]
    .astype(str)
    .str.strip()
    .str.title()
)

df["category"] = df["category"].astype(str).str.strip()

df = df.dropna(subset=["date", "amount"])

df["month"] = df["date"].dt.to_period("M").astype(str)


# 3. DASHBOARD HEADER

st.title("💰 Financial Intelligence Dashboard")

st.caption(
    "Track your income, expenses, savings and financial habits."
)

st.divider()

# 4. SIDEBAR FILTER
st.sidebar.title("Dashboard Controls")

st.sidebar.markdown("---")

st.sidebar.subheader("📅 Date Filters")

available_months = sorted(
    df["month"].dropna().unique().tolist()
)

selected_month = st.sidebar.selectbox(
    "Select Month",
    options=["All Months"] + available_months,
    key="dashboard_month_filter"
)

if selected_month == "All Months":
    filtered_df = df.copy()
else:
    filtered_df = df[
        df["month"] == selected_month
    ].copy()

# 5. FINANCIAL CALCULATIONS

income = filtered_df.loc[
    filtered_df["type"] == "Income", "amount"
].sum()

expenses = filtered_df.loc[
    filtered_df["type"] == "Expense", "amount"
].sum()

balance = income - expenses

savings_rate = (
    (balance / income) * 100
    if income > 0 else 0
)

# 6. FINANCIAL METRICS

st.subheader("Financial Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="💰 Total Income",
        value=f"₹{income:,.0f}"
    )

with col2:
    st.metric(
        label="💸 Total Expenses",
        value=f"₹{expenses:,.0f}"
    )

with col3:
    st.metric(
        label="🏦 Remaining Balance",
        value=f"₹{balance:,.0f}"
    )

with col4:
    st.metric(
        label="📈 Savings Rate",
        value=f"{savings_rate:.2f}%"
    )

# 7. MONTHLY FINANCIAL SUMMARY

monthly_summary = df.pivot_table(
    index="month",
    columns="type",
    values="amount",
    aggfunc="sum",
    fill_value=0
)

monthly_summary = monthly_summary.reindex(
    columns=["Income", "Expense"],
    fill_value=0
)

monthly_summary["Balance"] = (
    monthly_summary["Income"] -
    monthly_summary["Expense"]
)

monthly_chart = monthly_summary.reset_index()

# 8. MONTHLY INCOME VS EXPENSES

fig, ax = plt.subplots(figsize=(10, 5))

monthly_summary[["Income", "Expense"]].plot(
    kind="bar",
    ax=ax,
    width=0.7
)

style_chart(
    ax,
    "Monthly Income vs Expenses",
    "Month",
    "Amount (₹)"
)

plt.xticks(rotation=45)
plt.tight_layout()

st.pyplot(fig)

plt.close(fig)

# 9. EXPENSES BY CATEGORY

st.subheader("📊 Expense Analysis")

expense_data = filtered_df[
    filtered_df["type"] == "Expense"
]

category_expenses = (
    expense_data.groupby("category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

col1, col2 = st.columns(2)

with col1:

    st.write("Expenses by Category")

    if not category_expenses.empty:

        category_chart = (
            category_expenses
            .rename_axis("Category")
            .reset_index(name="Amount")
        )

        st.bar_chart(
            category_chart,
            x="Category",
            y="Amount",
            horizontal=True
        )

    else:
        st.info("No expense data available.")

# 10. EXPENSE DISTRIBUTION

with col2:

    st.write("Expense Distribution")

    if not category_expenses.empty:

        fig, ax = plt.subplots(figsize=(7, 5))

        fig.patch.set_alpha(0)
        ax.set_facecolor("none")

        ax.pie(
            category_expenses,
            labels=category_expenses.index,
            autopct="%1.1f%%",
            startangle=90,
            textprops={"color": "white"}
        )

        ax.set_title(
            "Spending Distribution",
            color="white"
        )

        # Save chart into memory
        buf = io.BytesIO()

        fig.savefig(
            buf,
            format="png",
            transparent=True,
            dpi=200,
            bbox_inches="tight"
        )

        # Display chart in Streamlit
        st.image(
            buf.getvalue(),
            use_container_width=True
        )

        plt.close(fig)

    else:
        st.info("No expense data available.")

# 11. MONTHLY REMAINING BALANCE


st.subheader("💰 Monthly Remaining Balance")

st.bar_chart(
    data=monthly_chart,
    x="month",
    y="Balance",
    x_label="Month",
    y_label="Balance (INR)"
)

df["date"] = pd.to_datetime(df["date"])

#  12. TRANSACTION HISTORY

st.subheader("📋 Transaction History")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "date": st.column_config.DateColumn(
            "Transaction Date",
            format="DD MMM YYYY"
        ),

        "category": st.column_config.TextColumn(
            "Category"
        ),

        "amount": st.column_config.NumberColumn(
            "Amount (₹)",
            format="₹%.2f"
        ),

        "type": st.column_config.TextColumn(
            "Transaction Type"
        )
    }
)


# 13. FINANCIAL INSIGHT


st.subheader("💡 Financial Insights")

if not category_expenses.empty:

    highest_category = category_expenses.idxmax()
    highest_amount = category_expenses.max()

    st.write(
        f"Your highest spending category is "
        f"**{highest_category}**, with expenses of "
        f"**₹{highest_amount:,.0f}**."
    )

if balance >= 0:

    st.success(
        f"You have a positive remaining balance of ₹{balance:,.0f}."
    )

else:

    st.warning(
        f"Your expenses exceed your income by ₹{abs(balance):,.0f}."
    )

# 14. FOOTER

st.divider()

st.caption(
    "Financial Intelligence Dashboard | "
    "Python | Pandas | Matplotlib | Streamlit"
)


# 15. FINANCIAL INSIGHT

st.divider()

st.title("💡 Advanced Financial Insights")

# choose a category to analysis
if selected_month == "All Months":
    insight_month = monthly_summary.index[-1]
else:
    insight_month = selected_month



# 1. EXPENSE RATIO ANALYSIS

st.subheader("1. Income vs Expenses Analysis")

if income > 0:
    expense_ratio = (expenses / income) * 100

    st.metric(
        "Expense Ratio",
        f"{expense_ratio:.2f}%")

    st.write(
        F"you are spending {expense_ratio:.2f}%"
        " Of your income on expenses."
    )
else:
    st.info("No income data available for the selected month.")


# 2. SAVINGS ANALYSIS

st.subheader("2. Savings Analysis")

col1, col2 = st.columns(2)  

with col1:
    st.metric(
        "Total Savings ",
        f"₹{balance:,.0f}"
    )
with col2:
    st.metric(
        "Savings Rate",
        f"{savings_rate:.2f}%"
    )

if balance > 0:
    st.success(
        "Your income is higher than your expenses. " \
        "You are saving money."
    )
elif balance < 0:
    st.warning(
        "Your expenses are higher than your income. " \
        "You are overspending."
    )

else:
    st.info(
        "Your income and expenses are equal. ")


# 3 MONTHLY GROWTH ANALYSIS

st.subheader("3. Monthly Growth Analysis")

# Get available months
available_months = monthly_summary.index.tolist()

# Handle All Months selection
if selected_month == "All Months":

    insight_month = available_months[-1]

else:

    insight_month = selected_month

# Find current month position
current_position = available_months.index(
    insight_month
)

# Check previous month availability
if current_position > 0:

    previous_month = available_months[
        current_position - 1
    ]

    # Current and previous income
    current_income = monthly_summary.loc[
        insight_month, "Income"
    ]

    previous_income = monthly_summary.loc[
        previous_month, "Income"
    ]

    # Current and previous expenses
    current_expenses = monthly_summary.loc[
        insight_month, "Expense"
    ]

    previous_expenses = monthly_summary.loc[
        previous_month, "Expense"
    ]

    # Calculate income growth
    if previous_income > 0:

        income_growth = (
            (current_income - previous_income)
            / previous_income
        ) * 100

        income_result = f"{income_growth:+.2f}%"

    else:

        income_result = "N/A"

    # Calculate expense growth
    if previous_expenses > 0:

        expense_growth = (
            (current_expenses - previous_expenses)
            / previous_expenses
        ) * 100

        expense_result = f"{expense_growth:+.2f}%"

    else:

        expense_result = "N/A"

    # Display results
    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Income Growth",
            income_result
        )

    with col2:

        st.metric(
            "Expense Growth",
            expense_result
        )

    st.caption(
        f"Comparing {insight_month} "
        f"with {previous_month}"
    )

else:

    st.info(
        "No previous month available for comparison."
    )


# 4. HIGHEST SPENDING CATEGORY ANALYSIS

st.subheader("4. Highest Spending Category Analysis")

if not category_expenses.empty:

    highest_category = category_expenses.idxmax()   
    highest_amount = category_expenses.max()

    st.metric(
        "Highest Spending Category",
        highest_category
    )

    st.write(
        f"You spent ₹{highest_amount:,.0f} "
        f"on {highest_category}."
    )
else:
        st.info("No expense categories available.")


# 5. UNUSUAL SPENDING DETECTION

st.subheader("5. Unusual Spending Detection")

expense_history = df[
    df["type"] == "Expense"
]

if not expense_history.empty:

    monthly_category = expense_history.pivot_table(
        index="month",
        columns="category",
        values="amount",
        aggfunc="sum",
        fill_value=0
    )

    monthly_category = monthly_category.reindex(
        index=available_months,
        columns=sorted(
            expense_history["category"].unique()
        ),
        fill_value=0
    )

    previous_months = [
        month for month in available_months
        if month < insight_month
    ]

    if previous_months:

        historical_average = (
            monthly_category.loc[previous_months]
            .mean()
        )

        current_spending = monthly_category.loc[
            insight_month
        ]

        unusual_spending = current_spending[
            (current_spending > historical_average * 1.5)
            & (historical_average > 0)
        ]

        if not unusual_spending.empty:

            unusual_table = pd.DataFrame({
                "Category": unusual_spending.index,
                "Current Spending": unusual_spending.values,
                "Previous Monthly Average": (
                    historical_average.loc[
                        unusual_spending.index
                    ].values
                )
            })

            st.warning(
                "Some categories have spending "
                "more than 50% Above their historical average."
            )

            st.dataframe(
                unusual_table,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success(
                "No unusually high category spending "
                "was detected using our 50% threshold."
            )

    else:

        st.info(
            "More historical months are needed "
            "to detect unusual spending."
        )

else:

    st.info("No expense records available.")

