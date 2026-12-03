# Assignment 3 — Project Showcase

* **Project Link:** https://github.com/mehulchavan11/PromptForge-AI

### 3 Lines on Why It's Hard
1. **Unpredictable real-world datasets:** Dynamically profiling arbitrary user-uploaded CSVs in Pandas—handling inconsistent schemas, mixed data types, and missing values—without hardcoding column names or letting malformed inputs crash downstream logic.
2. **Preventing LLM hallucinations from breaking execution:** Constraining Gemini 2.5 Flash outputs so analytical insights and Plotly chart configurations stay grounded in actual dataset columns and statistics rather than inventing non-existent fields or broken parameters.
3. **Orchestrating state and context limits interactively:** Managing multi-step Streamlit session state across live LLM calls while keeping dataset summaries compact enough to stay within prompt token limits and maintain low response latency across five iterative versions.