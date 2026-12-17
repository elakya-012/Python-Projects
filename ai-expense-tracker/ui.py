import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from tracker import load_expenses, add_expense, FILE_NAME
from categorizer import parse_expense_text

st.set_page_config(page_title="Expense Tracker BI", page_icon="💸", layout="wide")

CATEGORY_MAP = {
    "Food & Dining": "Food",
    "Groceries": "Food",
    "Transport": "Travel",
    "Bills & Utilities": "Bills",
    "Entertainment": "Fun",
    "Health": "Health",
    "Shopping": "Shopping",
    "Other": "Other",
}

# Soft, readable light-mode pill styling
PILL_STYLES = {
    "Food": ("#e0f2fe", "#0369a1", "#bae6fd"),
    "Travel": ("#dbeafe", "#1d4ed8", "#bfdbfe"),
    "Bills": ("#fce7f3", "#be185d", "#fbcfe8"),
    "Fun": ("#f3e8ff", "#7e22ce", "#e9d5ff"),
    "Health": ("#ccfbf1", "#0f766e", "#99f6e4"),
    "Shopping": ("#fae8ff", "#a21caf", "#f5d0fe"),
    "Other": ("#f1f5f9", "#334155", "#e2e8f0"),
}

# Monochromatic rare palettes (darkest shade = highest spend)
OCEAN_BLUE_SHADES = [
    "#03045e", "#023e8a", "#0077b6", "#0096c7", "#00b4d8", "#48cae4", "#90e0ef"
]
MAGENTA_SHADES = [
    "#590d22", "#800f2f", "#a4133c", "#c9184a", "#ff4d6d", "#ff758f", "#ff8fa3"
]


def map_category(raw_cat: str) -> str:
    return CATEGORY_MAP.get(raw_cat, raw_cat if raw_cat in PILL_STYLES else "Other")


# Clean Light Power BI / Tableau CSS with high-contrast text
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
        color: #0f172a;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
        max-width: 1320px;
    }
    /* Ensure Streamlit widget labels are dark and legible */
    label, .stMarkdown, .stTextInput label, .stMultiSelect label, .stSelectbox label, .stNumberInput label {
        color: #0f172a !important;
    }
    .project-tag {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.4px;
        color: #0077b6;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .main-title {
        font-size: 38px;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 2px;
        line-height: 1.1;
    }
    .subtitle {
        font-size: 15px;
        color: #475569;
        margin-bottom: 18px;
    }
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #0077b6;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    }
    .kpi-card.magenta { border-top-color: #c9184a; }
    .kpi-card.deep-blue { border-top-color: #023e8a; }
    .kpi-card.berry { border-top-color: #800f2f; }
    .kpi-label {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.7px;
        color: #64748b;
        text-transform: uppercase;
        margin-bottom: 6px;
    }
    .kpi-val {
        font-size: 30px;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.1;
    }
    .section-heading {
        font-size: 14px;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: 0.8px;
        margin-top: 22px;
        margin-bottom: 10px;
        text-transform: uppercase;
    }
    .chart-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 16px 18px 6px 18px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        margin-bottom: 14px;
    }
    .expense-table {
        width: 100%;
        border-collapse: collapse;
        background: #ffffff;
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
        border: 1px solid #e2e8f0;
        margin-top: 8px;
    }
    .expense-table th {
        text-align: left;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        color: #475569;
        text-transform: uppercase;
        padding: 13px 16px;
        background: #f8fafc;
        border-bottom: 1px solid #e2e8f0;
    }
    .expense-table th.amount-col, .expense-table td.amount-col {
        text-align: right;
    }
    .expense-table td {
        padding: 13px 16px;
        font-size: 14px;
        color: #1e293b;
        border-bottom: 1px solid #f1f5f9;
    }
    .date-cell { color: #64748b !important; }
    .item-cell { font-weight: 600; color: #0f172a !important; }
    .pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
    }
    .status-bar {
        background: #0f172a;
        color: #f8fafc;
        padding: 12px 18px;
        border-radius: 10px;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 13px;
        margin-top: 18px;
    }
    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button {
        background: linear-gradient(90deg, #0077b6, #c9184a) !important;
        color: #ffffff !important;
        border-radius: 999px !important;
        border: none !important;
        padding: 8px 20px !important;
        font-weight: 700 !important;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stFormSubmitButton > button:hover {
        opacity: 0.92 !important;
    }
</style>
""", unsafe_allow_html=True)

expenses = load_expenses()
df_all = pd.DataFrame(expenses) if expenses else pd.DataFrame(columns=["date", "item", "category", "amount"])

# Header + Action Button
h1, h2 = st.columns([4, 1])
with h1:
    st.markdown('<div class="project-tag">AI EXPENSE ANALYTICS • BI DASHBOARD</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-title">Expense Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Clean light-mode analytics with Ocean Blue & Magenta visual themes.</div>', unsafe_allow_html=True)
with h2:
    st.write("")
    st.write("")
    if st.button("+ Add expense", type="primary", use_container_width=True):
        st.session_state["show_form"] = not st.session_state.get("show_form", False)

# Expandable manual form
if st.session_state.get("show_form", False):
    with st.form("add_expense_form", clear_on_submit=True):
        c1, c2, c3 = st.columns([2, 1, 1])
        item = c1.text_input("Item", placeholder="e.g., Coffee & snacks")
        category = c2.selectbox("Category", list(PILL_STYLES.keys()))
        amount = c3.number_input("Amount (₹)", min_value=1, value=250, step=10)
        submitted = st.form_submit_button("Save expense")
        if submitted and item.strip():
            add_expense(item.strip(), category, amount)
            st.session_state["show_form"] = False
            st.session_state["last_msg"] = f"Saved **{item.strip()}** (₹{amount:,}) → **{category}**"
            st.rerun()

# AI Quick Add bar
with st.form("ai_quick_add", clear_on_submit=True):
    q1, q2 = st.columns([5, 1])
    raw_text = q1.text_input(
        "AI Quick Add",
        placeholder="✨ AI Quick Add — e.g., 'Swiggy biryani 320' or 'paid 180 for Uber auto'",
        label_visibility="collapsed",
    )
    ai_submit = q2.form_submit_button("Add with AI", use_container_width=True)
    if ai_submit:
        if not raw_text.strip():
            st.warning("Type an expense first (e.g., 'Swiggy biryani 320').")
        else:
            desc, amt, raw_cat = parse_expense_text(raw_text.strip())
            if amt is None:
                st.error("Could not find an amount. Please include a number.")
            else:
                mapped_cat = map_category(raw_cat)
                add_expense(desc, mapped_cat, amt)
                st.session_state["last_msg"] = f"Added **{desc}** (₹{amt:,.0f}) → **{mapped_cat}**"
                st.rerun()

if st.session_state.get("last_msg"):
    st.success(st.session_state.pop("last_msg"))

# Slicer / Category Filter Bar
if not df_all.empty:
    all_cats = sorted(df_all["category"].unique().tolist())
    selected_cats = st.multiselect("Filter by Category (Slicer)", options=all_cats, default=all_cats)
    df = df_all[df_all["category"].isin(selected_cats)].copy() if selected_cats else df_all.copy()
else:
    df = df_all.copy()

# KPI Row
total_spent = float(df["amount"].sum()) if not df.empty else 0.0
tx_count = len(df)
avg_tx = (total_spent / tx_count) if tx_count else 0.0
top_cat = df.groupby("category")["amount"].sum().idxmax() if not df.empty else "—"

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f'<div class="kpi-card"><div class="kpi-label">Total Spent</div><div class="kpi-val">₹{total_spent:,.0f}</div></div>', unsafe_allow_html=True)
k2.markdown(f'<div class="kpi-card magenta"><div class="kpi-label">Transactions</div><div class="kpi-val">{tx_count}</div></div>', unsafe_allow_html=True)
k3.markdown(f'<div class="kpi-card deep-blue"><div class="kpi-label">Avg / Expense</div><div class="kpi-val">₹{avg_tx:,.0f}</div></div>', unsafe_allow_html=True)
k4.markdown(f'<div class="kpi-card berry"><div class="kpi-label">Top Category</div><div class="kpi-val">{top_cat}</div></div>', unsafe_allow_html=True)

# Interactive 2x2 BI Chart Grid
if not df.empty:
    plotly_config = {"scrollZoom": False, "displayModeBar": False}
    cat_df = df.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False).reset_index(drop=True)

    # Assign Ocean Blue shades by rank (darkest = highest)
    ocean_colors = [OCEAN_BLUE_SHADES[i % len(OCEAN_BLUE_SHADES)] for i in range(len(cat_df))]
    # Assign Magenta shades by rank (darkest = highest)
    magenta_colors = [MAGENTA_SHADES[i % len(MAGENTA_SHADES)] for i in range(len(cat_df))]

    st.markdown('<div class="section-heading">Analytics Overview</div>', unsafe_allow_html=True)
    r1c1, r1c2 = st.columns(2)

    # Chart 1: Ocean Blue Shades Horizontal Bar Chart
    with r1c1:
        st.markdown('<div class="chart-card"><div class="kpi-label">Spending by Category (Ocean Blue)</div>', unsafe_allow_html=True)
        bar_df = cat_df.iloc[::-1].copy()
        bar_colors = ocean_colors[::-1]
        bar_fig = go.Figure(
            go.Bar(
                x=bar_df["amount"],
                y=bar_df["category"],
                orientation="h",
                marker=dict(color=bar_colors, line=dict(width=0)),
                text=[f"₹{v:,.0f}" for v in bar_df["amount"]],
                textposition="outside",
                textfont=dict(color="#0f172a", size=12),
                hovertemplate="<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>",
            )
        )
        bar_fig.update_layout(
            height=300,
            margin=dict(l=10, r=42, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#0f172a"),
            xaxis=dict(title="", fixedrange=True, gridcolor="#e2e8f0", tickfont=dict(color="#334155")),
            yaxis=dict(title="", fixedrange=True, tickfont=dict(color="#0f172a")),
        )
        st.plotly_chart(bar_fig, use_container_width=True, config=plotly_config)
        st.markdown('</div>', unsafe_allow_html=True)

    # Chart 2: Magenta Shades Donut Chart
    with r1c2:
        st.markdown('<div class="chart-card"><div class="kpi-label">Budget Distribution (Magenta)</div>', unsafe_allow_html=True)
        donut_fig = go.Figure(
            go.Pie(
                labels=cat_df["category"],
                values=cat_df["amount"],
                hole=0.6,
                marker=dict(colors=magenta_colors, line=dict(color="#ffffff", width=2)),
                textposition="inside",
                textinfo="percent",
                textfont=dict(color="#ffffff", size=12),
                hovertemplate="<b>%{label}</b><br>₹%{value:,.0f} (%{percent})<extra></extra>",
            )
        )
        donut_fig.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#0f172a"),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.18,
                xanchor="center",
                x=0.5,
                font=dict(color="#0f172a"),
            ),
            annotations=[dict(text=f"₹{total_spent:,.0f}", x=0.5, y=0.5, font_size=20, font_color="#0f172a", showarrow=False)],
        )
        st.plotly_chart(donut_fig, use_container_width=True, config=plotly_config)
        st.markdown('</div>', unsafe_allow_html=True)

    r2c1, r2c2 = st.columns(2)

    # Chart 3: Cumulative Spend Trend (Ocean Blue Area)
    with r2c1:
        st.markdown('<div class="chart-card"><div class="kpi-label">Cumulative Spend Trend</div>', unsafe_allow_html=True)
        trend_df = df.copy()
        trend_df["cumulative"] = trend_df["amount"].cumsum()
        trend_fig = go.Figure(
            go.Scatter(
                x=list(range(1, len(trend_df) + 1)),
                y=trend_df["cumulative"],
                text=trend_df["date"] + " — " + trend_df["item"],
                mode="lines+markers",
                line=dict(color="#0077b6", width=3),
                marker=dict(size=7, color="#023e8a", line=dict(color="#ffffff", width=1.5)),
                fill="tozeroy",
                fillcolor="rgba(0, 150, 199, 0.14)",
                hovertemplate="<b>%{text}</b><br>Cumulative: ₹%{y:,.0f}<extra></extra>",
            )
        )
        trend_fig.update_layout(
            height=290,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#0f172a"),
            xaxis=dict(title="Transaction #", fixedrange=True, gridcolor="#e2e8f0", tickfont=dict(color="#334155")),
            yaxis=dict(title="", fixedrange=True, gridcolor="#e2e8f0", tickfont=dict(color="#334155")),
        )
        st.plotly_chart(trend_fig, use_container_width=True, config=plotly_config)
        st.markdown('</div>', unsafe_allow_html=True)

    # Chart 4: Top 6 Individual Expenses (Magenta Gradient Shades)
    with r2c2:
        st.markdown('<div class="chart-card"><div class="kpi-label">Top Expenses (Magenta Shades)</div>', unsafe_allow_html=True)
        top_df = df.sort_values("amount", ascending=False).head(6).iloc[::-1].reset_index(drop=True)
        top_colors = [MAGENTA_SHADES[min(i, len(MAGENTA_SHADES) - 1)] for i in range(len(top_df) - 1, -1, -1)]
        top_fig = go.Figure(
            go.Bar(
                x=top_df["amount"],
                y=top_df["item"],
                orientation="h",
                marker=dict(color=top_colors, line=dict(width=0)),
                text=[f"₹{v:,.0f}" for v in top_df["amount"]],
                textposition="outside",
                textfont=dict(color="#0f172a", size=12),
                hovertemplate="<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>",
            )
        )
        top_fig.update_layout(
            height=290,
            margin=dict(l=10, r=42, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#0f172a"),
            xaxis=dict(title="", fixedrange=True, gridcolor="#e2e8f0", tickfont=dict(color="#334155")),
            yaxis=dict(title="", fixedrange=True, tickfont=dict(color="#0f172a")),
        )
        st.plotly_chart(top_fig, use_container_width=True, config=plotly_config)
        st.markdown('</div>', unsafe_allow_html=True)

# Expense Table
st.markdown('<div class="section-heading">Transaction Ledger</div>', unsafe_allow_html=True)
rows_html = ""
for _, e in df.iterrows():
    cat = e.get("category", "Other")
    bg, fg, border = PILL_STYLES.get(cat, PILL_STYLES["Other"])
    rows_html += (
        f'<tr>'
        f'<td class="date-cell">{e["date"]}</td>'
        f'<td class="item-cell">{e["item"]}</td>'
        f'<td><span class="pill" style="background:{bg};color:{fg};border:1px solid {border};">{cat}</span></td>'
        f'<td class="amount-col item-cell">₹{e["amount"]:,.0f}</td>'
        f'</tr>'
    )

table_html = (
    '<table class="expense-table">'
    '<thead><tr>'
    '<th>DATE</th><th>ITEM</th><th>CATEGORY</th>'
    '<th class="amount-col">AMOUNT</th>'
    '</tr></thead>'
    '<tbody>' + rows_html + '</tbody>'
    '</table>'
)
st.markdown(table_html, unsafe_allow_html=True)

st.markdown(
    f'<div class="status-bar">💾 Synced {len(df_all)} expenses from {FILE_NAME} • Viewing {len(df)} filtered records</div>',
    unsafe_allow_html=True,
)