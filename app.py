import streamlit as st
import pandas as pd
import plotly.express as px

from utils import (
    preprocess_data,
    train_model,
    predict_price,
    export_full_report
)

st.set_page_config(page_title="Real Estate AI Dashboard", layout="wide")

st.title("🏠 Real Estate Analytics & AI Dashboard")

# ---------------- UPLOAD ----------------
file = st.file_uploader("Upload Excel File", type=["xlsx"])

if file:

    df = pd.read_excel(file)
    df = preprocess_data(df)

    st.success("Data Loaded Successfully!")

    # ---------------- FILTERS ----------------
    st.sidebar.header("Filters")

    year = st.sidebar.selectbox("Year", sorted(df["Year"].unique()))
    precinct = st.sidebar.selectbox("Precinct", df["Precinct"].unique())
    property_type = st.sidebar.selectbox("Property Type", df["Property Type"].unique())

    filtered_df = df[
        (df["Year"] == year) &
        (df["Precinct"] == precinct) &
        (df["Property Type"] == property_type)
    ]

    # ---------------- KPIs ----------------
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", len(filtered_df))
    col2.metric("Avg Price", f"{filtered_df['Avg Price (PKR)'].mean():,.0f}")
    col3.metric("Avg Price/Marla", f"{filtered_df['Price per Marla (PKR)'].mean():,.0f}")

    st.markdown("---")

    # ---------------- CHARTS ----------------

    st.subheader("📈 Monthly Price Trend")
    fig1 = px.line(filtered_df, x="Month", y="Avg Price (PKR)")
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("🏢 Precinct Wise Price")
    fig2 = px.bar(df, x="Precinct", y="Avg Price (PKR)")
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("🏠 Property Type Distribution")
    fig3 = px.pie(df, names="Property Type")
    st.plotly_chart(fig3)

    st.subheader("🔥 Correlation Heatmap")
    corr = df[["Avg Price (PKR)", "Price per Marla (PKR)", "Year", "Month"]].corr()
    fig4 = px.imshow(corr, text_auto=True)
    st.plotly_chart(fig4)

    # ---------------- ML MODEL ----------------
    model_data = train_model(df)

    st.markdown("---")
    st.subheader("🔮 Price Prediction")

    input_year = st.number_input("Year", 2015, 2035, 2025)
    input_month = st.slider("Month", 1, 12, 6)

    pred_precinct = st.selectbox("Precinct (Prediction)", df["Precinct"].unique())
    pred_type = st.selectbox("Property Type (Prediction)", df["Property Type"].unique())

    if st.button("Predict Price"):
        result = predict_price(model_data, input_year, input_month, pred_precinct, pred_type)
        st.success(f"Predicted Price: {result:,.0f} PKR")

    # ---------------- EXPORT ----------------
    st.markdown("---")
    st.subheader("📥 Export Full Excel Report")

    excel_file = export_full_report(df, filtered_df)

    st.download_button(
        label="⬇ Download Excel Report (Full Analytics)",
        data=excel_file,
        file_name="real_estate_full_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )