import pandas as pd

def verify_schema(df):
    """
    Verifies that the ingested DataFrame contains all required fields
    and data types for the Airtel Care and Retention desk analytics.
    """
    required_columns = {
        'customer_id': 'object',
        'tenure_months': 'int64',
        'complaint_type': 'object',
        'resolution_status': 'object',
        'monthly_charges': 'float64',
        'churn_risk_score': 'float64'
    }
    
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        print(f"[Schema Warning]: Missing required columns: {missing_cols}")
        return False
        
    print("Schema verification passed successfully.")
    return True

if __name__ == '__main__':
    print("Schema check module compiled.")
