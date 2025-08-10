import streamlit as st
import pandas as pd
import plotly.express as px

# Page config
st.set_page_config(page_title="Superstore Dashboard", layout="wide")

# Title
st.title("📊 Superstore Sales Dashboard")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("superstore_dataset.csv", encoding='ISO-8859-1')
    df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True, errors='coerce')
    df = df.dropna(subset=['Order Date'])  # drop rows where date conversion failed
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("🧰 Filter Options")
categories = st.sidebar.multiselect("Select Category", df['Category'].unique(), default=df['Category'].unique())
regions = st.sidebar.multiselect("Select Region", df['Region'].unique(), default=df['Region'].unique())

min_date = df['Order Date'].min()
max_date = df['Order Date'].max()

start_date, end_date = st.sidebar.date_input("📅 Select Date Range",
                                              [min_date, max_date],
                                              min_value=min_date,
                                              max_value=max_date)

# Filter the data
filtered_df = df[
    (df['Category'].isin(categories)) &
    (df['Region'].isin(regions)) &
    (df['Order Date'] >= pd.to_datetime(start_date)) &
    (df['Order Date'] <= pd.to_datetime(end_date))
]

# KPIs
total_sales = filtered_df['Sales'].sum()
total_profit = filtered_df['Profit'].sum()
avg_discount = filtered_df['Discount'].mean()
total_orders = filtered_df['Order ID'].nunique()

col1, col2, col3, col4 = st.columns(4)
col1.metric("💰 Total Sales", f"${total_sales:,.2f}")
col2.metric("📈 Total Profit", f"${total_profit:,.2f}")
col3.metric("🔖 Avg. Discount", f"{avg_discount:.2%}")
col4.metric("🧾 Total Orders", total_orders)

st.markdown("---")

# 📅 Monthly Sales Trend
monthly_sales = filtered_df.groupby(filtered_df['Order Date'].dt.to_period('M'))['Sales'].sum().reset_index()
monthly_sales['Order Date'] = monthly_sales['Order Date'].astype(str)
fig1 = px.line(monthly_sales, x='Order Date', y='Sales', title="📅 Monthly Sales Trend", markers=True, template='plotly_white')
st.plotly_chart(fig1, use_container_width=True)

# 🏙️ Top 10 Cities by Sales
top_cities = filtered_df.groupby('City')['Sales'].sum().sort_values(ascending=False).head(10).reset_index()
fig2 = px.bar(top_cities, x='City', y='Sales', title="🏙️ Top 10 Cities by Sales", text='Sales', template='plotly_white')
fig2.update_traces(texttemplate='%{text:.2s}', textposition='outside')
st.plotly_chart(fig2, use_container_width=True)

# 📂 Profit by Category
category_profit = filtered_df.groupby('Category')['Profit'].sum().reset_index()
fig3 = px.bar(category_profit, x='Category', y='Profit', title="📂 Profit by Category", color='Profit', template='plotly_white')
st.plotly_chart(fig3, use_container_width=True)

# 💸 Discount vs Profit
fig4 = px.scatter(filtered_df, x='Discount', y='Profit', color='Category',
                  title="💸 Discount vs Profit", opacity=0.6, template='plotly_white')
st.plotly_chart(fig4, use_container_width=True)
