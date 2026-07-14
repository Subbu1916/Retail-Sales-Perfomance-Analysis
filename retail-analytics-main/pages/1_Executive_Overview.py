# ABOUTME: Executive overview page showing high-level KPIs and trends.
# ABOUTME: Displays year-over-year comparisons and segment analysis.

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import os

# load dataset from CSV
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
file_path = os.path.join(BASE_DIR, "data", "processed", "orders_clean.csv")
df = pd.read_csv(file_path)
df['order_date'] = pd.to_datetime(df['order_date'])

st.set_page_config(page_title="Executive Overview", page_icon="📊", layout="wide")

st.title("Executive Overview")
st.markdown("High-level business metrics and performance indicators")
st.divider()

# Year selector
col1, col2 = st.columns([1, 3])
with col1:
    years = sorted(df['order_date'].dt.year.unique())
    if years:
        selected_year = st.selectbox("Select Year", years, index=len(years) - 1)
    else:
        selected_year = pd.Timestamp.now().year

# KPIs for selected year
filtered_year = df[df['order_date'].dt.year == selected_year]
if not filtered_year.empty:
    orders = filtered_year.shape[0]
    revenue = filtered_year['sale_price'].sum()
    profit = filtered_year['profit'].sum()
    avg_margin = filtered_year['profit_margin'].mean()
    avg_order_value = filtered_year['sale_price'].mean()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Orders", f"{orders:,}")
    col2.metric("Revenue", f"${revenue:,.0f}")
    col3.metric("Profit", f"${profit:,.0f}")
    col4.metric("Avg Margin", f"{avg_margin:.1f}%")
    col5.metric("Avg Order Value", f"${avg_order_value:.2f}")

st.divider()

# Year-over-Year Comparison
st.subheader("Year-over-Year Performance")

df_yoy = df.groupby(df['order_date'].dt.year).agg(
    revenue=('sale_price', 'sum'),
    profit=('profit', 'sum'),
    orders=('order_id', 'count'),
    avg_margin=('profit_margin', 'mean')
).reset_index().rename(columns={'order_date': 'year'})

if not df_yoy.empty:
    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            df_yoy,
            x='year',
            y=['revenue', 'profit'],
            barmode='group',
            title='Revenue vs Profit by Year',
            labels={'value': 'Amount ($)', 'variable': 'Metric', 'year': 'Year'}
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        df_subcats = (
            df.groupby('sub_category')['sale_price']
              .sum()
              .reset_index()
              .sort_values('sale_price', ascending=False)
              .head(10)
        )
        if not df_subcats.empty:
            fig = px.bar(
                df_subcats,
                x='sale_price',
                y='sub_category',
                orientation='h',
                title='Top 10 Sub-Categories by Revenue',
                labels={'sale_price': 'Revenue ($)', 'sub_category': 'Sub-Category'}
            )
            fig.update_traces(marker_color='#2ecc71')
            fig.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)

# Segment Analysis
st.subheader("Customer Segment Analysis")

df_segment = (
    df.groupby('segment')
      .agg(orders=('order_id', 'count'),
           revenue=('sale_price', 'sum'),
           profit=('profit', 'sum'),
           avg_margin=('profit_margin', 'mean'))
      .reset_index()
      .sort_values('revenue', ascending=False)
)

if not df_segment.empty:
    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            df_segment,
            values='revenue',
            names='segment',
            title='Revenue by Segment'
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Discount Impact on Profit Margins
        def discount_tier(pct):
            if pct == 0:
                return 'No Discount'
            if pct <= 10:
                return '1-10%'
            if pct <= 20:
                return '11-20%'
            return '>20%'

        df_discount = (
            df.assign(discount_tier=df['discount_percent'].apply(discount_tier))
              .groupby('discount_tier')
              .agg(orders=('order_id', 'count'), avg_margin=('profit_margin', 'mean'))
              .reset_index()
              .sort_values('avg_margin', ascending=False)
        )
        if not df_discount.empty:
            fig = px.bar(
                df_discount,
                x='discount_tier',
                y='avg_margin',
                title='Discount Impact on Profit Margin',
                labels={'avg_margin': 'Profit Margin (%)', 'discount_tier': 'Discount Tier'},
                color='avg_margin',
                color_continuous_scale='RdYlGn'
            )
            fig.update_layout(
                xaxis={'categoryorder': 'array', 'categoryarray': ['No Discount', '1-10%', '11-20%', '>20%']}
            )
            st.plotly_chart(fig, use_container_width=True)

    # Data table
    st.subheader("Segment Details")
    display_df = df_segment.copy()
    display_df['revenue'] = display_df['revenue'].apply(lambda x: f"${x:,.2f}")
    display_df['profit'] = display_df['profit'].apply(lambda x: f"${x:,.2f}")
    display_df['avg_margin'] = display_df['avg_margin'].apply(lambda x: f"{x:.2f}%")
    st.dataframe(display_df, use_container_width=True)
