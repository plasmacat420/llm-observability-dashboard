"""
Example: using ObservabilityClient to wrap OpenAI calls.
Requires: pip install openai llm-obs
Set OPENAI_API_KEY before running.
"""

import asyncio
import os

# from openai import AsyncOpenAI
from llm_obs import ObservabilityClient

# Initialize
obs = ObservabilityClient(
    api_url="http://localhost:8000",
    app_name="my-chatbot",
)

# openai_client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


@obs.trace(tags=["production", "chat"], metadata={"feature": "qa"})
async def generate_response(prompt: str):
    """Wrapped OpenAI call — automatically logged to Observatory."""
    # return await openai_client.chat.completions.create(
    #     model="gpt-4o",
    #     messages=[{"role": "user", "content": prompt}],
    # )
    # Demo: simulate a completion object
    class FakeUsage:
        prompt_tokens = len(prompt.split()) * 2
        completion_tokens = 50
        total_tokens = prompt_tokens + completion_tokens

    class FakeMessage:
        content = f"Response to: {prompt}"

    class FakeChoice:
        message = FakeMessage()

    class FakeCompletion:
        model = "gpt-4o"
        choices = [FakeChoice()]
        usage = FakeUsage()

    return FakeCompletion()


async def main():
    print("Sending 5 test prompts to Observatory...")
    prompts = [
        "Explain async Python in one sentence.",
        "What is the CAP theorem?",
        "Write a hello world in Rust.",
        "How do LLM embeddings work?",
        "What's the best way to cache API responses?",
    ]
    for prompt in prompts:
        result = await generate_response(prompt)
        print(f"  Logged: '{prompt[:40]}...' → {result.usage.total_tokens} tokens")

    print("\nAll calls logged! Open http://localhost:5173 to see them in the dashboard.")


if __name__ == "__main__":
    asyncio.run(main())
