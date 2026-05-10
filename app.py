import streamlit as st
import asyncio
from src.core.nvidia_client import NvidiaClient
from src.core.parallel_engine import ParallelEngine
from src.core.synthesizer import GTSynthesizer

# --- Configuration ---
API_KEY = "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"

# --- Page Setup ---
st.set_page_config(
    page_title="GTU AI Optimizer",
    page_icon="🧠",
    layout="wide"
)

st.title("🎓 GTU AI Optimizer: Complex Thinking Mode")
st.markdown("""
This tool uses **Parallel Synthesis Architecture**. For complex queries, it launches three
independent AI experts (**Strict Examiner**, **Logic Specialist**, and **Student Advocate**)
to synthesize a perfect GTU-standard answer.
""")

# --- Logic Integration ---
# We need a wrapper since Streamlit isn't natively async for top-level calls
def run_thinking_pipeline(user_input):
    # 1. Setup Clients
    client = NvidiaClient(API_KEY)

    # Wrapper to make the sync NvidiaClient.call async for the ParallelEngine
    async def api_wrapper(sys, user):
        return await asyncio.to_thread(client.call, sys, user)

    engine = ParallelEngine(api_wrapper)
    synth = GTSynthesizer(api_wrapper)

    # 2. Execute Parallel Paths
    personas = synth.get_personas()

    # Use asyncio.run to execute the async pipeline in a sync Streamlit environment
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        # Parallel Generation
        parallel_results = loop.run_until_complete(engine.generate_parallel_responses(user_input, personas))

        # Synthesis
        final_answer = loop.run_until_complete(synth.synthesize_final_answer(user_input, parallel_results))

        return parallel_results, final_answer
    finally:
        loop.close()

# --- UI Layout ---
with st.sidebar:
    st.header("Settings")
    mode = st.radio("Thinking Mode", ["⚡ Standard", "🧠 Complex Synthesis"], index=1)
    st.info("Complex Synthesis activates 3 parallel agents and a final synthesizer judge.")

user_input = st.text_area("Enter your GTU Question or Answer for grading:",
                         placeholder="e.g. Explain the 7-mark structure of GTU exams...",
                         height=150)

if st.button("Run Analysis"):
    if not user_input:
        st.warning("Please enter some text first!")
    else:
        with st.spinner("🧠 AI is thinking in parallel..."):
            if mode == "🧠 Complex Synthesis":
                try:
                    results, final = run_thinking_pipeline(user_input)

                    # Final Answer Display
                    st.subheader("🎯 Final Synthesized Result")
                    st.markdown(final)

                    # Expanded Thought Process
                    with st.expander("🔍 View Expert Reasoning Paths"):
                        cols = st.columns(3)
                        for i, res in enumerate(results):
                            with cols[i]:
                                st.markdown(f"**{res['persona']}**")
                                st.caption(res['output'])

                except Exception as e:
                    st.error(f"An error occurred: {e}")
            else:
                # Standard Mode (Single Path)
                client = NvidiaClient(API_KEY)
                response = client.call("You are a helpful GTU assistant.", user_input)
                st.subheader("⚡ Standard Response")
                st.markdown(response)

st.markdown("---")
st.caption("Powered by Kimi-k2.6 via NVIDIA NIM | Architecture: Parallel Synthesis")
