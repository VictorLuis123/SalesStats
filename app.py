import streamlit as st
import plotly.graph_objects as go
from data import load_global_profit
from data import load_expenses


@st.cache_data(ttl=300)  # cache for 5 minutes
def cached_load_global_profit(year, month):
    return load_global_profit(year, month)



def show_bar_graph_plotly(days, profit, title, keyword_x = "Day", keyword_y = "Profit",keyword_hover = "Profit"):
    fig = go.Figure()

    # Dynamic hovertemplate with HTML formatting
    hovertemplate = (
        f"<b><span style='color:#2E86C1'>{keyword_x}</span></b>: %{{customdata}}<br>"
        f"<b><span style='color:#27AE60'>{keyword_hover}</span></b>: %{{y:$}}<br>"  # Currency formatting
        "<extra></extra>"
    )
    
    fig.add_bar(
        x=days,
        y=profit,
        customdata=days,
        hovertemplate= hovertemplate,
        marker_color=["green" if p >= 0 else "red" for p in profit]
    )

    fig.add_hline(y=0)

    fig.update_layout(
        title=title,
        xaxis_title=keyword_x,
        yaxis_title=keyword_y,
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
    global_profit_dict = cached_load_global_profit(year, month)
st.metric("Total Profit", sum(global_profit_dict.values()))

fig = show_bar_graph_plotly(
    list(global_profit_dict.keys()),
    list(global_profit_dict.values()),
    "Global Profit")
st.plotly_chart(fig, use_container_width=True)

expenses_dictionary = load_expenses(year, month)

st.metric("Total Expenses", sum(expenses_dictionary.values()))

fig = show_bar_graph_plotly(
    list(expenses_dictionary.keys()),
    list(expenses_dictionary.values()),
    "Expenses",
    "Day",
    "Expenses",
    "Daily expense"
    )
st.plotly_chart(fig, use_container_width=True)
