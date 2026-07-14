# ABOUTME: Main Streamlit dashboard entry point for retail analytics.
# ABOUTME: CSV-based version (No Database Required)

import streamlit as st
import plotly.express as px
import pandas as pd
import os

# ----------------------------------
# Page configuration
# ----------------------------------
st.set_page_config(
    page_title="Retail Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------
# Custom CSS
# ----------------------------------
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------------------------
# Load CSV Data (Correct Path)
# ----------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(BASE_DIR, "data", "processed", "orders_clean.csv")

if not os.path.exists(file_path):
    st.error(f"CSV file not found at: {file_path}")
    st.stop()

df = pd.read_csv(file_path)
df['order_date'] = pd.to_datetime(df['order_date'])

# ----------------------------------
# Header
# ----------------------------------
st.title("Retail Orders Analytics Dashboard")
st.markdown("*Analyzing 9,900+ orders to drive business insights*")
st.divider()

# ----------------------------------
# Sidebar
# ----------------------------------
with st.sidebar:
    st.header("About This Project")
    st.markdown("""
    This dashboard analyzes retail order data to provide:
    - Sales performance metrics
    - Product analysis
    - Regional insights
    - Time-series trends

    **Tech Stack:**
    - Data Source: CSV
    - Frontend: Streamlit
    - Charts: Plotly
    """)

    st.divider()
    st.markdown("**Mode:** CSV Version")

# ----------------------------------
# KPI Calculations
# ----------------------------------
total_orders = df.shape[0]
total_revenue = df['sale_price'].sum()
total_profit = df['profit'].sum()

avg_profit_margin = (total_profit / total_revenue * 100) if total_revenue != 0 else 0

# ----------------------------------
# KPI Display
# ----------------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Orders", f"{total_orders:,}")
col2.metric("Total Revenue", f"${total_revenue:,.2f}")
col3.metric("Total Profit", f"${total_profit:,.2f}")
col4.metric("Avg Profit Margin", f"{avg_profit_margin:.2f}%")

st.divider()

# ----------------------------------
# Revenue Trend (Monthly)
# ----------------------------------
st.subheader("Revenue Trend Over Time")

df_trend = df.copy()
df_trend['month'] = df_trend['order_date'].dt.to_period('M').astype(str)

df_trend = (
    df_trend.groupby('month')['sale_price']
    .sum()
    .reset_index()
)

fig_trend = px.line(
    df_trend,
    x='month',
    y='sale_price',
    title="Monthly Revenue Trend",
    labels={'month': 'Month', 'sale_price': 'Revenue ($)'}
)

st.plotly_chart(fig_trend, use_container_width=True)

# ----------------------------------
# Two Column Layout
# ----------------------------------
col1, col2 = st.columns(2)

# ----------------------------------
# Top 10 Products
# ----------------------------------
with col1:
    st.subheader("Top 10 Products by Revenue")

    df_products = (
        df.groupby(['product_id', 'category'])['sale_price']
        .sum()
        .reset_index()
        .sort_values(by='sale_price', ascending=False)
        .head(10)
    )

    fig_products = px.bar(
        df_products,
        x='sale_price',
        y='product_id',
        orientation='h',
        color='category',
        title="Top Revenue Products"
    )

    fig_products.update_layout(yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig_products, use_container_width=True)

# ----------------------------------
# Sales by Region
# ----------------------------------
with col2:
    st.subheader("Sales by Region")

    df_region = (
        df.groupby('region')['sale_price']
        .sum()
        .reset_index()
        .sort_values(by='sale_price', ascending=False)
    )

    fig_region = px.pie(
        df_region,
        values='sale_price',
        names='region',
        title="Revenue Distribution by Region"
    )

    st.plotly_chart(fig_region, use_container_width=True)

# ----------------------------------
# Footer
# ----------------------------------
st.divider()
st.markdown("""
**Navigation:** Use the sidebar to explore different analysis pages:
- Executive Overview
- Product Analysis
- Regional Performance
- Time Series
""")