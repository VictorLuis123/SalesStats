import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

from data import load_global_profit

@st.cache_data(ttl=300)  # cache for 5 minutes
def cached_load_global_profit(year, month):
    return load_global_profit(year, month)


def show_bar_graph(days, profit, title):
    fig, ax = plt.subplots()

    ax.bar(days, profit)
    ax.axhline(0)

    ax.set_xlabel("Day")
    ax.set_ylabel("Profit")
    ax.set_title(title)

    ax.set_xticks(days)
    labels = [str(d) if d % 5 == 0 else "" for d in days]
    ax.set_xticklabels(labels, rotation=45)

    ax.yaxis.set_major_locator(MultipleLocator(250))
    plt.tight_layout()

    return fig


# ===== STREAMLIT APP =====
st.set_page_config(page_title="Business Dashboard", layout="wide")
st.title("📊 Business Dashboard")

if st.button("🔄 Refresh data"):
    st.cache_data.clear()
    st.rerun()

year = st.selectbox("Year", [2025, 2026], index=1)
month = st.selectbox("Month", list(range(1, 13)), index=0)

with st.spinner("Loading data..."):
    days, profit = cached_load_global_profit(year, month)

st.metric("Total Profit", sum(profit))

fig = show_bar_graph(days, profit, "Global Profit")
st.pyplot(fig)
