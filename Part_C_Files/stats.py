import pandas as pd
import os

def load_and_describe():
    desc_path = 'descriptives.csv'
    outlier_path = 'outliers.csv'
    
    if os.path.exists(desc_path):
        df_desc = pd.read_csv(desc_path)
        print("--- Descriptive Statistics Preview ---")
        print(df_desc.head())
    else:
        print("descriptives.csv not found locally")
        
    if os.path.exists(outlier_path):
        df_out = pd.read_csv(outlier_path)
        print("
--- Outliers Preview ---")
        print(df_out.head())
    else:
        print("outliers.csv not found locally")

if __name__ == '__main__':
    load_and_describe()
