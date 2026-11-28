import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"

# Load master dataset
df = pd.read_csv(DATA_PATH / "master_business_dataset.csv")

# Keep delivered orders
df = df[df["order_status"] == "delivered"].copy()

# Create order-level dataset
orders = df.groupby("order_id").agg(
    revenue=("total_payment", "first")
).reset_index()

# Calculate baseline metrics
total_revenue = orders["revenue"].sum()
total_orders = len(orders)
average_order_value = total_revenue / total_orders

print("\n========== BASELINE BUSINESS METRICS ==========")
print(f"Total Revenue: ${total_revenue:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Average Order Value: ${average_order_value:,.2f}")

# Take business assumptions from user
discount = float(input("\nEnter discount percentage: "))
order_growth = float(input("Enter expected order growth percentage: "))

# Validate inputs
if not 0 <= discount <= 100 or order_growth < -100:
    raise ValueError("Invalid scenario percentages.")

# Calculate scenario
discount_rate = discount / 100
growth_rate = order_growth / 100

projected_orders = total_orders * (1 + growth_rate)

projected_revenue = (
    total_revenue
    * (1 - discount_rate)
    * (1 + growth_rate)
)

revenue_change = projected_revenue - total_revenue

percentage_change = (
    revenue_change / total_revenue
) * 100

print("\n========== WHAT-IF SIMULATION ==========")
print(f"Discount Applied: {discount}%")
print(f"Expected Order Growth: {order_growth}%")

print(f"\nProjected Orders: {projected_orders:,.0f}")
print(f"Projected Revenue: ${projected_revenue:,.2f}")
print(f"Revenue Change: ${revenue_change:,.2f}")
print(f"Revenue Change Percentage: {percentage_change:.2f}%")

if revenue_change > 0:
    print("\nBusiness Insight: Revenue is expected to increase.")
elif revenue_change < 0:
    print("\nBusiness Insight: Revenue is expected to decrease.")
else:
    print("\nBusiness Insight: Revenue is expected to remain unchanged.")

# Save scenario results
results = pd.DataFrame([{
    "discount_percentage": discount,
    "expected_order_growth": order_growth,
    "baseline_revenue": total_revenue,
    "projected_revenue": projected_revenue,
    "revenue_change": revenue_change,
    "revenue_change_percentage": percentage_change
}])

results.to_csv(DATA_PATH / "what_if_results.csv", index=False)

print("\nWhat-if analysis completed successfully!")