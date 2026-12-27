import pandas as pd
import os

def ingest_data(file_path):
    """
    Loads the dataset from the specified path.
    Supports CSV and Excel files.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Target ingestion file not found: {file_path}")
    
    print(f"Ingesting data from {file_path}...")
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith(('.xls', '.xlsx')):
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Please provide a CSV or Excel file.")
        
    print(f"Successfully ingested {len(df)} rows and {len(df.columns)} columns.")
    return df

if __name__ == '__main__':
    # Example run
    print("Ingestion module compiled.")
