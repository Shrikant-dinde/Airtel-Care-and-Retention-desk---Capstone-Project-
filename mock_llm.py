# Mock LLM generation service
class MockLLM:
    def __init__(self, model_name="retention-llama-8b"):
        self.model_name = model_name

    def generate(self, prompt, max_tokens=100):
        print(f"[LLM] Generating response using model: {self.model_name}")
        if "offer" in prompt.lower():
            return "Mock Offer: Upgrade to the Platinum plan with a 15% discount for 6 months."
        return "Mock Response: Customer intent processed as positive."

if __name__ == "__main__":
    llm = MockLLM()
    response = llm.generate("Draft retention offer for customer account.")
    print("LLM Output:", response)
