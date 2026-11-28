import requests
import pandas as pd
from pathlib import Path

# ==========================================
# OLLAMA CONFIGURATION
# ==========================================

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"

# Dataset Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "datasets" / "cleaned"


# ==========================================
# FUNCTION 1: LOAD BUSINESS DATA
# ==========================================

def get_business_context():

    try:

        # Load datasets
        master_df = pd.read_csv(
            DATA_PATH / "master_business_dataset.csv"
        )

        segment_df = pd.read_csv(
            DATA_PATH / "customer_segments.csv"
        )

        retention_df = pd.read_csv(
            DATA_PATH / "customer_retention_recommendations.csv"
        )

        # ==================================
        # BUSINESS KPIs
        # ==================================

        delivered = master_df[
            master_df["order_status"] == "delivered"
        ]

        orders = delivered.groupby("order_id").agg(
            revenue=("total_payment", "first")
        ).reset_index()

        total_revenue = orders["revenue"].sum()

        total_orders = len(orders)

        total_customers = delivered[
            "customer_unique_id"
        ].nunique()

        average_order_value = (
            total_revenue / total_orders
            if total_orders > 0 else 0
        )

        # ==================================
        # CUSTOMER SEGMENTATION
        # ==================================

        segment_counts = (
            segment_df["customer_segment"]
            .value_counts()
            .to_dict()
        )

        # Find largest customer segment
        largest_segment = max(
            segment_counts,
            key=segment_counts.get
        )

        largest_segment_count = segment_counts[
            largest_segment
        ]

        # ==================================
        # CUSTOMER RETENTION RISK
        # ==================================

        retention_counts = (
            retention_df["retention_risk"]
            .value_counts()
            .to_dict()
        )

        high_risk_customers = retention_counts.get(
            "High Risk", 0
        )

        total_retention_customers = len(retention_df)

        high_risk_percentage = (
            high_risk_customers /
            total_retention_customers * 100
            if total_retention_customers > 0 else 0
        )

        # ==================================
        # TOP 5 PRODUCT CATEGORIES
        # ==================================

        top_categories = (
            delivered.groupby("product_category_name")["price"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
            .to_dict()
        )

        # ==================================
        # PREPARE BUSINESS CONTEXT
        # ==================================

        context = f"""

        AI BUSINESS INTELLIGENCE SYSTEM
        ======================================

        BUSINESS KPIs:

        Total Revenue: ${total_revenue:,.2f}

        Total Orders: {total_orders:,}

        Total Customers: {total_customers:,}

        Average Order Value: ${average_order_value:,.2f}


        CUSTOMER SEGMENTATION:

        Total Customer Segments:

        {segment_counts}


        IMPORTANT SEGMENT ANALYSIS:

        The largest customer segment is:

        {largest_segment}

        Number of customers:

        {largest_segment_count:,}

        This segment has the highest number of customers
        among all available customer segments.


        CUSTOMER RETENTION RISK:

        {retention_counts}


        HIGH RISK CUSTOMER ANALYSIS:

        Total High Risk Customers:

        {high_risk_customers:,}

        High Risk Customer Percentage:

        {high_risk_percentage:.2f}%


        TOP 5 PRODUCT CATEGORIES BY SALES:

        {top_categories}


        """

        return context

    except Exception as e:

        return f"Business data could not be loaded: {str(e)}"


# ==========================================
# FUNCTION 2: ASK AI
# ==========================================

def ask_ai(question):

    # Retrieve actual business information
    business_context = get_business_context()
        # ==================================
    # EXACT CUSTOMER SEGMENT ANSWERING
    # ==================================

    normalized_question = question.lower()

    if (
        "segment" in normalized_question
        and any(word in normalized_question for word in [
            "most", "largest", "highest", "maximum"
        ])
    ):

        segment_df = pd.read_csv(
            DATA_PATH / "customer_segments.csv"
        )

        segment_counts = (
            segment_df["customer_segment"]
            .value_counts()
        )

        largest_segment = segment_counts.idxmax()

        largest_count = int(segment_counts.max())

        return (
            f"The largest customer segment is "
            f"{largest_segment} with "
            f"{largest_count:,} customers."
        )

    # Create AI Prompt
    prompt = f"""

    You are an intelligent AI Business Intelligence Copilot.

    You help business owners understand their business
    performance and make data-driven decisions.

    Use the following actual business data:

    {business_context}


    USER QUESTION:

    {question}


    IMPORTANT INSTRUCTIONS:

    1. Always use the provided business data for
       questions about this business.

    2. Never invent or modify business statistics.

    3. When asked about the largest customer segment,
       use the explicitly provided LARGEST SEGMENT
       information.

    4. Do not confuse customer segmentation with
       customer retention risk categories.

    5. When asked about revenue, orders or customers,
       use the exact KPI values provided.

    6. When asked about high-risk customers,
       use the exact high-risk customer count.

    7. If information is unavailable, clearly say so.

    8. Explain answers in simple English.

    9. Provide practical business recommendations
       whenever appropriate.

    10. Use headings and bullet points.

    11. Do not contradict the supplied business data.

    Provide an accurate and helpful answer.

    """

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result["response"]

    except requests.exceptions.RequestException as e:

        return f"Error connecting to AI model: {str(e)}"


# ==========================================
# FUNCTION 3: TEST AI COPILOT
# ==========================================

if __name__ == "__main__":

    questions = [

        "What is our total revenue?",

        "Which customer segment has the most customers?",

        "How many high-risk customers do we have?",

        "What percentage of customers are high risk?",

        "Suggest strategies to improve customer retention."

    ]

    for question in questions:

        print("\n" + "=" * 60)

        print("QUESTION:", question)

        answer = ask_ai(question)

        print("\nAI ANSWER:")

        print(answer)
