from pathlib import Path
import calendar

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="E-commerce Sales Dashboard", layout="wide")

@st.cache_data
def load():
    d = pd.read_csv(Path(__file__).parent / "sales_data.csv", parse_dates=["OrderDate"])
    d["Year"] = d.OrderDate.dt.year.astype(str)
    d["Month"] = d.OrderDate.dt.month
    return d

df = load()
st.title("E-commerce Sales Dashboard")
st.caption("Synthetic data, 2025–2026")

for col in ["Year", "Region", "Category"]:
    options = sorted(df[col].unique())
    chosen = st.sidebar.multiselect(col, options, default=options)
    df = df[df[col].isin(chosen)]

if df.empty:
    st.warning("No data for these filters.")
    st.stop()

sales, profit, orders = df.Sales.sum(), df.Profit.sum(), df.OrderID.nunique()
k = st.columns(4)
k[0].metric("Total Sales", f"₹{sales/1e5:,.1f} L")
k[1].metric("Total Profit", f"₹{profit/1e5:,.1f} L")
k[2].metric("Profit Margin", f"{profit/sales:.1%}")
k[3].metric("Orders", f"{orders:,}")

def total(by, value="Sales"):
    return df.groupby(by, as_index=False)[value].sum()

overview, products = st.tabs(["Overview", "Products & Regions"])
with overview:
    left, right = st.columns([2, 1])
    left.plotly_chart(px.line(total(["Year", "Month"]), x="Month", y="Sales",
                              color="Year", markers=True, title="Monthly Sales by Year")
                      .update_xaxes(tickvals=list(range(1, 13)), ticktext=list(calendar.month_abbr)[1:]))
    right.plotly_chart(px.pie(total("Category"), names="Category", values="Sales",
                              hole=0.5, title="Sales by Category"))
with products:
    left, right = st.columns(2)
    left.plotly_chart(px.bar(total("Product", "Profit").sort_values("Profit"),
                             x="Profit", y="Product", orientation="h",
                             title="Profit by Product"))
    right.plotly_chart(px.bar(total("Region"), x="Region", y="Sales",
                              title="Sales by Region"))
    city = df.groupby("City").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"),
                                  Orders=("OrderID", "nunique"))
    city["Margin %"] = (city.Profit / city.Sales * 100).round(1)
    st.dataframe(city.sort_values("Sales", ascending=False))
