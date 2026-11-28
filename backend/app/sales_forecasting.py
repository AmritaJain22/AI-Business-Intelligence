import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from prophet import Prophet

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(
    DATA_PATH / "master_business_dataset.csv"
)

# Convert purchase timestamp
df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

# Keep delivered orders
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset
orders = df.groupby("order_id").agg(
    revenue=("total_payment", "first"),
    order_date=("order_purchase_timestamp", "first")
).reset_index()

# Monthly revenue
monthly_sales = orders.resample(
    "MS",
    on="order_date"
)["revenue"].sum().reset_index()

# Prophet requires ds and y columns
prophet_df = monthly_sales.rename(
    columns={
        "order_date": "ds",
        "revenue": "y"
    }
)

print("\nHistorical Monthly Revenue:")
print(prophet_df)

# Train Prophet model
model = Prophet(
    yearly_seasonality=False,
    weekly_seasonality=False,
    daily_seasonality=False
)

model.fit(prophet_df)

# Forecast next 6 months
future = model.make_future_dataframe(
    periods=6,
    freq="MS"
)

forecast = model.predict(future)

# Display forecast
print("\n========== SALES FORECAST ==========")

print(
    forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]]
    .tail(6)
    .to_string(index=False)
)

# Save forecast
forecast.to_csv(
    DATA_PATH / "sales_forecast.csv",
    index=False
)

# Plot forecast
fig = model.plot(forecast)

plt.title("Sales Revenue Forecast")
plt.xlabel("Month")
plt.ylabel("Revenue")

plt.tight_layout()

plt.savefig(DATA_PATH / "sales_forecast.png")

plt.show()

print("\nSales forecasting completed successfully!")