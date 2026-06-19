import pandas as pd
import numpy as np
from io import BytesIO
from sklearn.ensemble import RandomForestRegressor

import matplotlib.pyplot as plt

model = None

# ---------------- CLEANING ----------------
def preprocess_data(df):

    df.columns = [c.strip() for c in df.columns]
    df = df.fillna(0)

    for col in ["YoY Growth %", "MoM Growth %"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.replace("%", "")
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df


# ---------------- TRAIN MODEL ----------------
def train_model(df):

    global model

    X = pd.concat([
        df[["Year", "Month"]],
        pd.get_dummies(df[["Precinct", "Property Type"]])
    ], axis=1)

    y = df["Avg Price (PKR)"]

    model = RandomForestRegressor(n_estimators=150, random_state=42)
    model.fit(X, y)

    return (model, X.columns)


# ---------------- PREDICTION ----------------
def predict_price(model_data, year, month, precinct, property_type):

    model, cols = model_data

    base = pd.DataFrame([[year, month]], columns=["Year", "Month"])
    cat = pd.get_dummies(pd.DataFrame([[precinct, property_type]],
                                       columns=["Precinct", "Property Type"]))

    full = pd.concat([base, cat], axis=1)

    for c in cols:
        if c not in full.columns:
            full[c] = 0

    full = full[cols]

    return model.predict(full)[0]


# ---------------- EXPORT FULL REPORT ----------------
def export_full_report(df, filtered_df):

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        # ---------------- SHEETS ----------------
        df.to_excel(writer, sheet_name="All Data", index=False)
        filtered_df.to_excel(writer, sheet_name="Filtered Data", index=False)

        summary = pd.DataFrame({
            "Metric": [
                "Total Records",
                "Average Price",
                "Max Price",
                "Min Price"
            ],
            "Value": [
                len(filtered_df),
                filtered_df["Avg Price (PKR)"].mean(),
                filtered_df["Avg Price (PKR)"].max(),
                filtered_df["Avg Price (PKR)"].min()
            ]
        })

        summary.to_excel(writer, sheet_name="Summary", index=False)

        # ---------------- DATA ANALYTICS SHEETS ----------------
        df.groupby("Month")["Avg Price (PKR)"].mean().reset_index().to_excel(writer, sheet_name="Monthly Trend", index=False)

        df.groupby("Precinct")["Avg Price (PKR)"].mean().reset_index().to_excel(writer, sheet_name="Precinct Analysis", index=False)

        df["Property Type"].value_counts().reset_index().to_excel(writer, sheet_name="Property Type", index=False)

        corr = df[["Avg Price (PKR)", "Price per Marla (PKR)", "Year", "Month"]].corr()
        corr.to_excel(writer, sheet_name="Correlation")

        # ---------------- CHARTS AS IMAGES ----------------

        # Monthly Trend Chart
        plt.figure()
        df.groupby("Month")["Avg Price (PKR)"].mean().plot(kind="line")
        plt.title("Monthly Trend")
        plt.savefig("monthly.png")
        plt.close()

        # Precinct Chart
        plt.figure()
        df.groupby("Precinct")["Avg Price (PKR)"].mean().plot(kind="bar")
        plt.title("Precinct Analysis")
        plt.savefig("precinct.png")
        plt.close()

        # Property Type Chart
        plt.figure()
        df["Property Type"].value_counts().plot(kind="pie", autopct="%1.1f%%")
        plt.title("Property Type Distribution")
        plt.savefig("property.png")
        plt.close()

        img_info = pd.DataFrame({
            "Charts Saved As": ["monthly.png", "precinct.png", "property.png"]
        })

        img_info.to_excel(writer, sheet_name="Charts Info", index=False)

    output.seek(0)
    return output