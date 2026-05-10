import asyncio
import sys
from src.core.nvidia_client import NvidiaClient
from src.core.parallel_engine import ParallelEngine
from src.core.synthesizer import GTSynthesizer

async def main():
    # 1. Setup API and Logic
    API_KEY = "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"
    client = NvidiaClient(API_KEY)

    # The ParallelEngine expects an async-compatible function
    # Since NvidiaClient.call is synchronous (using requests),
    # we wrap it to be async.
    async def api_wrapper(system_prompt, user_prompt):
        return await asyncio.to_thread(client.call, system_prompt, user_prompt)

    engine = ParallelEngine(api_wrapper)
    synth = GTSynthesizer(api_wrapper)

    print("\n--- 🧠 GTU AI COMPLEX THINKING MODE ---")
    print("Type 'exit' to quit.")

    while True:
        user_input = input("\nUser: ")
        if user_input.lower() == 'exit':
            break

        # --- TRIGGER LOGIC: COMPLEX THINKING MODE ---
        # We trigger this if:
        # 1. User explicitly asks for "complex thinking" or "deep dive"
        # 2. The input looks like a 7-mark answer (long text)
        # 3. The prompt contains keywords like 'explain', 'derive', 'compare'

        complex_keywords = ["complex", "deep dive", "think", "derive", "explain", "compare", "7-mark"]
        is_complex = any(kw in user_input.lower() for kw in complex_keywords) or len(user_input) > 150

        if is_complex:
            print("\n[Thinking Mode: ACTIVE 🧠] Launching parallel synthesis...")

            # 1. Execute Parallel Paths
            personas = synth.get_personas()
            parallel_results = await engine.generate_parallel_responses(user_input, personas)

            # Display the "inner thoughts" (optional, for transparency)
            print("\n--- Internal Reasoning Paths ---")
            for res in parallel_results:
                print(f"[{res['persona']}]: {res['output'][:100]}...")

            # 2. Synthesize into Final Answer
            final_answer = await synth.synthesize_final_answer(user_input, parallel_results)
            print("\n--- Final Synthesized Answer ---")
            print(final_answer)
        else:
            print("\n[Standard Mode: ACTIVE ⚡]")
            # Simple single-path response
            response = await api_wrapper("You are a helpful GTU assistant.", user_input)
            print(f"AI: {response}")

if __name__ == "__main__":
    asyncio.run(main())
