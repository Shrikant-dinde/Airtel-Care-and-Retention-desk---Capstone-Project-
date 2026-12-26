# Mock data generator for capstone pipeline
import pandas as pd
import random

def generate_data(num_records=10):
    data = {
        "customer_id": [f"A-{1000+i}" for i in range(num_records)],
        "tier": [random.choice(["Platinum", "Gold", "Silver"]) for _ in range(num_records)],
        "tenure_months": [random.randint(1, 120) for _ in range(num_records)],
        "monthly_charges": [round(random.uniform(20.0, 150.0), 2) for _ in range(num_records)]
    }
    return pd.DataFrame(data)

if __name__ == "__main__":
    df = generate_data()
    df.to_csv("generated_customers.csv", index=False)
    print("Mock data generated successfully:", df.shape)
