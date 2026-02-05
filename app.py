import streamlit as st
import plotly.graph_objects as go
from data import load_global_profit
from data import load_expenses


@st.cache_data(ttl=300)  # cache for 5 minutes
def cached_load_global_profit(year, month):
    return load_global_profit(year, month)



def show_bar_graph_plotly(days, profit, title):
    fig = go.Figure()

    fig.add_bar(
        x=days,
        y=profit,
        customdata=days,
        hovertemplate="Day: %{customdata}<br>Profit: %{y}<extra></extra>",
        marker_color=["green" if p >= 0 else "red" for p in profit]
    )

    fig.add_hline(y=0)

    fig.update_layout(
        title=title,
        xaxis_title="Day",
        yaxis_title="Profit",
        xaxis=dict(
            tickmode="array",
            tickvals=days,
            ticktext=[str(d) if d % 5 == 0 else "" for d in days]
        ),
        yaxis=dict(
            range=[-3000, 6000],  # Initial view
            autorange=False,  # Allows Plotly to auto-adjust if data doesn't fit
            fixedrange=True  # Allows user to zoom/pan
        ),
        template="plotly_white",
        height=500
    )

    return fig


# ===== STREAMLIT APP =====
st.set_page_config(page_title="Business Dashboard", layout="wide")
st.title("📊 Business Dashboard")

#THis button may be modified
if st.button("🔄 Refresh data"):
    st.cache_data.clear()
    st.rerun()

year = st.selectbox("Year", [2025, 2026], index=1)
month = st.selectbox("Month", list(range(1, 13)), index=0)

with st.spinner("Loading data..."):
    days, profit = cached_load_global_profit(year, month)

st.metric("Total Profit", sum(profit))

fig = show_bar_graph_plotly(days, profit, "Global Profit")
st.plotly_chart(fig, use_container_width=True)

days2, expenses = load_expenses(year, month)

fig = show_bar_graph_plotly(days2, expenses, "Expenses")
st.plotly_chart(fig, use_container_width=True)
