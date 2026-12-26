# Main orchestrator to run validation queries
from generator_data import generate_data
from mock_llm import MockLLM
from mock_api import MockAPI

def main():
    print("Starting capstone execution workflow...")
    data = generate_data(5)
    llm = MockLLM()
    api = MockAPI()

    for idx, row in data.iterrows():
        print(f"
Processing Customer: {row['customer_id']} (Tier: {row['tier']})")
        prompt = f"Generate offer for {row['customer_id']} with tenure {row['tenure_months']} months."
        offer = llm.generate(prompt)
        response = api.post_action("retention/offers", {
            "customer_id": row['customer_id'],
            "offer_applied": offer
        })
        print(f"API Dispatch: {response['status']}")

if __name__ == "__main__":
    main()
