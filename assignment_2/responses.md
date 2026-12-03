# Assignment 2 — LLM Architecture & Vector Databases

---

## 1. Self-Rating (LLM, Deep Learning, AI, ML)

Rating scale: **A** = Can code independently | **B** = Can code under supervision | **C** = Little or no understanding

| Domain | Rating | Practical Context |
| :--- | :---: | :--- |
| **LLM** | **A** | Independently built and shipped end-to-end LLM applications (`PromptForge-AI`, `prepwiseAI`) involving REST/SDK integration, prompt engineering, structured JSON output handling, and RAG workflows. |
| **AI** | **B** | Comfortable building applied AI/NLP pipelines (sentiment analysis, automated data reasoning, and agentic workflows); currently deepening hands-on expertise in AI security, guardrails, and adversarial testing. |
| **ML** | **B** | Solid grasp of Python data preprocessing, feature engineering, evaluation metrics, and classical ML workflows; can implement, tune, and validate standard models with documentation/guidance. |
| **Deep Learning** | **B** | Understand the core mechanics behind neural networks, embeddings, and Transformer architectures that power modern LLMs; comfortable adapting pre-trained models under supervision rather than training custom architectures from scratch. |

---

## 2. Key Architectural Components of an LLM-Based Chatbot

A production LLM chatbot is not just a frontend calling a model API—especially in a security-sensitive environment. It requires clear separation between **user input, trusted system instructions, external knowledge retrieval, and output validation**.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    U[User / Client App] --> GW[API Gateway<br/>AuthN/AuthZ & Rate Limiting]
    GW --> IG[Input Security Guardrails<br/>Prompt Injection Check & PII Redaction]
    IG -->|Blocked| BLK[Safe Refusal + Security Audit Log]
    IG -->|Allowed| ORC[Orchestrator / Router<br/>Intent Detection & Token Budget]

    ORC <--> MEM[(Conversation Memory<br/>Short-Term Window + Session Summary)]
    ORC --> RET[RAG Retrieval Layer<br/>Query Embedding + Hybrid Search + RBAC Filter]
    RET <--> VDB[(Vector Database +<br/>Document Store)]
    RET --> RR[Reranker & Context Builder]

    RR --> LLM[LLM Inference Engine<br/>Versioned System Prompt + Model Router]
    ORC -.->|Direct / Tool Calls| LLM

    LLM --> OG[Output Security Guardrails<br/>Groundedness, Policy & Data-Leak Check]
    OG --> U

    IG -.-> OBS[Observability & Audit Logs<br/>Latency, Tokens, Security Events]
    LLM -.-> OBS
    OG -.-> OBS