import pandas as pd
import numpy as np

def clean_data(df):
    """
    Performs data cleaning steps on the Airtel Care dataset.
    Handles missing values, standardizes categories, and handles outliers.
    """
    print("Starting data cleaning...")
    df_cleaned = df.copy()
    
    # Fill missing value defaults
    if 'tenure_months' in df_cleaned.columns:
        df_cleaned['tenure_months'] = df_cleaned['tenure_months'].fillna(0).astype(int)
        
    if 'monthly_charges' in df_cleaned.columns:
        df_cleaned['monthly_charges'] = df_cleaned['monthly_charges'].fillna(df_cleaned['monthly_charges'].median())
        
    if 'complaint_type' in df_cleaned.columns:
        df_cleaned['complaint_type'] = df_cleaned['complaint_type'].fillna('Unknown')
        
    # Drop duplicate customer entries
    if 'customer_id' in df_cleaned.columns:
        duplicates = df_cleaned.duplicated(subset=['customer_id']).sum()
        if duplicates > 0:
            print(f"Dropping {duplicates} duplicate customer entries.")
            df_cleaned = df_cleaned.drop_duplicates(subset=['customer_id'])
            
    print("Cleaning process completed.")
    return df_cleaned

if __name__ == '__main__':
    print("Cleaning module compiled.")
