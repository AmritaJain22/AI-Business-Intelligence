from app.ai_copilot import ask_ai
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"


# Helper function to load CSV files
def load_dataset(filename):

    file_path = DATA_PATH / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"{filename} not found"
        )
    return pd.read_csv(file_path)
# Initialize FastAPI
app = FastAPI(
    title="AI Business Intelligence API",
    description="Backend for Business Intelligence and Customer Intelligence System",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://ai-business-intelligence-1-zmkt.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to AI Business Intelligence System",
        "status": "Running"
    }


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "AI Business Intelligence"
    }


# Project information
@app.get("/api/project-info")
def project_info():
    return {
        "project_name": "AI-Powered Business Intelligence",
        "modules": [
            "Data Analytics",
            "Sales Forecasting",
            "Customer Intelligence",
            "Customer Segmentation",
            "Customer Retention Risk Analysis",
            "Anomaly Detection",
            "GenAI Business Copilot"
        ]
    }


# 1. Business KPIs
@app.get("/api/kpis")
def get_kpis():

    df = load_dataset("master_business_dataset.csv")
    df = df[df["order_status"] == "delivered"]

    orders = df.groupby("order_id").agg(
        revenue=("total_payment", "first")
    ).reset_index()

    return {
        "total_revenue": round(float(orders["revenue"].sum()), 2),
        "total_orders": int(len(orders)),
        "total_customers": int(df["customer_unique_id"].nunique()),
        "average_order_value": round(float(orders["revenue"].mean()), 2)
    }


# 2. Sales Forecast
@app.get("/api/sales-forecast")
def get_sales_forecast():

    df = load_dataset("sales_forecast.csv")

    forecast = df.tail(6)

    return forecast[
        ["ds", "yhat", "yhat_lower", "yhat_upper"]
    ].to_dict(orient="records")


# 3. Customer Segmentation
@app.get("/api/customer-segments")
def get_customer_segments():

    df = load_dataset("customer_segments.csv")

    return {
        "total_customers": int(len(df)),
        "segments": df["customer_segment"].value_counts().to_dict()
    }


# 4. Anomaly Detection
@app.get("/api/anomalies")
def get_anomalies(
    limit: int = 10,
    offset: int = 0
):

    if limit < 1 or limit > 100 or offset < 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid limit or offset"
        )

    df = load_dataset("anomaly_detection_results.csv")

    anomalies = df[
        df["anomaly_status"] == "Anomaly"
    ].copy()

    total_anomalies = len(anomalies)

    result = anomalies.iloc[offset:offset + limit].copy()

    # Replace NaN values with None for valid JSON
    result = result.astype(object).where(
        pd.notna(result),
        None
    )

    records = result.to_dict(orient="records")

    return {
        "total_anomalies": int(total_anomalies),
        "total_records": int(total_anomalies),
        "anomalies": records
    }
# 5. What-If Simulation
@app.get("/api/what-if")
def get_what_if(discount: float = 10, growth: float = 15):

    if not 0 <= discount <= 100 or growth < -100:
        raise HTTPException(
            status_code=400,
            detail="Invalid scenario inputs"
        )

    df = load_dataset("master_business_dataset.csv")
    df = df[df["order_status"] == "delivered"]

    orders = df.groupby("order_id").agg(
        revenue=("total_payment", "first")
    ).reset_index()

    baseline_revenue = orders["revenue"].sum()

    projected_revenue = (
        baseline_revenue
        * (1 - discount / 100)
        * (1 + growth / 100)
    )

    return {
        "discount_percentage": discount,
        "order_growth_percentage": growth,
        "baseline_revenue": round(float(baseline_revenue), 2),
        "projected_revenue": round(float(projected_revenue), 2),
        "revenue_change": round(
            float(projected_revenue - baseline_revenue), 2
        )
    }


# 6. Monthly Revenue
@app.get("/api/monthly-revenue")
def get_monthly_revenue():

    df = load_dataset("master_business_dataset.csv")

    df = df[df["order_status"] == "delivered"].copy()

    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"]
    )

    orders = df.groupby("order_id").agg({
        "total_payment": "first",
        "order_purchase_timestamp": "first"
    }).reset_index()

    orders["month"] = (
        orders["order_purchase_timestamp"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_revenue = (
        orders.groupby("month")["total_payment"]
        .sum()
        .reset_index()
    )

    return [
        {
            "month": row["month"],
            "revenue": round(float(row["total_payment"]), 2)
        }
        for _, row in monthly_revenue.iterrows()
    ]


# 7. Top Categories
@app.get("/api/top-categories")
def get_top_categories():

    df = load_dataset("master_business_dataset.csv")

    df = df[df["order_status"] == "delivered"].copy()

    category_sales = (
        df.groupby("product_category_name")["price"]
        .sum()
        .reset_index()
    )

    category_sales = category_sales.sort_values(
        by="price",
        ascending=False
    ).head(10)

    category_sales = category_sales.fillna("Unknown")

    return [
        {
            "category": row["product_category_name"],
            "sales": round(float(row["price"]), 2)
        }
        for _, row in category_sales.iterrows()
    ]


# =====================================================
# CUSTOMER RETENTION APIs
# =====================================================


# 8. Customer Retention Summary
@app.get("/api/retention-summary")
def get_retention_summary():

    df = load_dataset("customer_retention_recommendations.csv")

    risk_counts = df["retention_risk"].value_counts()

    total_customers = len(df)

    return {
        "total_customers": int(total_customers),

        "high_risk": int(risk_counts.get("High Risk", 0)),

        "medium_risk": int(risk_counts.get("Medium Risk", 0)),

        "low_risk": int(risk_counts.get("Low Risk", 0)),

        "active_loyal": int(risk_counts.get("Active/Loyal", 0)),

        "risk_percentages": {
            category: round(
                float(count / total_customers * 100), 2
            )
            for category, count in risk_counts.items()
        }
    }


# 9. Customer Retention Recommendations
@app.get("/api/retention-recommendations")
def get_retention_recommendations(
    risk: str = None,
    limit: int = 100,
    offset: int = 0
):

    if limit < 1 or limit > 1000 or offset < 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid limit or offset"
        )

    df = load_dataset("customer_retention_recommendations.csv")

    if risk:
        valid_risks = [
            "High Risk",
            "Medium Risk",
            "Low Risk",
            "Active/Loyal"
        ]

        if risk not in valid_risks:
            raise HTTPException(
                status_code=400,
                detail="Invalid retention risk category"
            )

        df = df[df["retention_risk"] == risk]

    total_records = len(df)

    result = df.iloc[offset:offset + limit]

    columns = [
        "customer_id",
        "customer_segment",
        "recency",
        "frequency",
        "monetary",
        "retention_risk",
        "risk_score",
        "retention_recommendation"
    ]

    return {
        "total_records": int(total_records),
        "customers": result[columns].to_dict(orient="records")
    }


# 10. High Risk Customers
@app.get("/api/high-risk-customers")
def get_high_risk_customers(limit: int = 100):

    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000"
        )

    df = load_dataset("customer_retention_recommendations.csv")

    high_risk = df[
        df["retention_risk"] == "High Risk"
    ].copy()

    high_risk = high_risk.sort_values(
        by="recency",
        ascending=False
    )

    columns = [
        "customer_id",
        "customer_segment",
        "recency",
        "frequency",
        "monetary",
        "retention_risk",
        "retention_recommendation"
    ]

    return {
        "total_high_risk_customers": int(len(high_risk)),
        "customers": high_risk[columns].head(limit).to_dict(
            orient="records"
        )
    }


# 11. Customer Segment vs Retention Risk
@app.get("/api/retention-segments")
def get_retention_segments():

    df = load_dataset("customer_retention_recommendations.csv")

    risk_table = pd.crosstab(
        df["customer_segment"],
        df["retention_risk"]
    )

    return {
        "segments": risk_table.reset_index().to_dict(
            orient="records"
        )
    }
class ChatRequest(BaseModel):
    question: str


@app.post("/api/ai-copilot")
def ai_copilot(request: ChatRequest):

    answer = ask_ai(request.question)

    return {
        "question": request.question,
        "answer": answer
    }