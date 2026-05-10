# GTU AI Study Portal — Feature Implementation Plan

**Date:** May 10, 2026  
**Baseline:** Existing vanilla JS portal at `/portal/` with 29 resources from `data.json`  
**Source Analysis:** [GTU_AI_Study_Session_Report.md](file:///Users/sagar/Desktop/presnol_rag/GTU_AI_Study_Session_Report.md)

---

## 1. Current System Audit

> [!NOTE]
> Your existing system already has a surprisingly strong foundation. The plan below builds **on top of it**, not from scratch.

### What You Already Have

| Asset | Location | Status |
|-------|----------|--------|
| **Web Portal** (HTML/CSS/JS) | [portal/](file:///Users/sagar/Desktop/presnol_rag/portal/) | ✅ Live at `localhost:8000` |
| **AI Chat Backend** (Streamlit + NVIDIA NIM) | [app.py](file:///Users/sagar/Desktop/presnol_rag/app.py) | ✅ Working — Kimi-k2.6, 3-agent parallel synthesis |
| **Parallel Engine** | [src/core/](file:///Users/sagar/Desktop/presnol_rag/src/core/) | ✅ `NvidiaClient`, `ParallelEngine`, `GTSynthesizer` |
| **68 Study PDFs** | `sem4/study_material/` | ✅ Includes subject codes `3140702`–`3140709` |
| **Vector Index** (ChromaDB) | `gtu_vector_index/` | ✅ Embeddings ready for RAG queries |
| **BM25 Index** | `gtu_bm25_index/bm25_index.pkl` | ✅ Full-text search ready |
| **Chunked Documents** | `gtu_chunks/all_chunks_perplexity.json` | ✅ Pre-chunked for retrieval |
| **Subject Master Data** | [gtu_subjects_master.json](file:///Users/sagar/Desktop/presnol_rag/gtu_subjects_master.json) | ✅ 6 subjects with topics |
| **Crawled Resources** | [gtu_master_intelligence.json](file:///Users/sagar/Desktop/presnol_rag/gtu_master_intelligence.json) | ✅ 29 scored resources |

### What's Missing (The Gap)

The portal is currently a **static resource browser**. The session report envisions it becoming an **AI-powered study companion**. The gap is:

1. **No AI integration in the portal** — The AI backend (`app.py`) and the web portal (`portal/`) are completely disconnected
2. **No interactivity beyond search/filter** — Students can only browse and download
3. **No study tools** — No solver, no cheatsheet builder, no quiz generation
4. **No API layer** — The portal reads a static JSON file; there's no server to handle AI requests

---

## 2. Feature Prioritization (From Session Report)

Based on your session report's phased approach, adapted to **what you can ship within your current vanilla JS + Python stack**:

### 🟢 Phase 1 — AI Study Tools (Week 1-2)
> Integrate AI directly into the existing portal. No framework migration needed.

| # | Feature | Inspired By | Effort |
|---|---------|-------------|--------|
| 1.1 | **AI Question Solver** | GPAI Solver | Medium |
| 1.2 | **AI Cheatsheet Generator** | GPAI Cheatsheet Builder | Medium |
| 1.3 | **Smart Resource Viewer** | Learn Your Way | Low |
| 1.4 | **FastAPI Backend** | Session Report architecture | Medium |

### 🟡 Phase 2 — Advanced AI Features (Week 3-4)
> Add intelligence layers that make the portal genuinely useful for exam prep.

| # | Feature | Inspired By | Effort |
|---|---------|-------------|--------|
| 2.1 | **AI Deep Explain** (3 styles) | GPAI Deep Explain | Medium |
| 2.2 | **Flashcard Generator** | GPAI AI Note | Low |
| 2.3 | **Quiz Generator** | Learn Your Way quizzes | Medium |
| 2.4 | **Topic Mind Map** | Learn Your Way mind maps | High |

### 🔴 Phase 3 — Personalization (Week 5+)
> Optional, advanced features from the session report.

| # | Feature | Inspired By | Effort |
|---|---------|-------------|--------|
| 3.1 | **Learn Your Way** personalization | Google Learn Your Way | High |
| 3.2 | **Agent Lightning** RL optimization | Microsoft Agent Lightning | Very High |

---

## 3. Architecture: How It All Connects

```mermaid
graph TB
    subgraph Frontend["Frontend (portal/)"]
        A[index.html] --> B[app.js]
        B --> C[Material Browser]
        B --> D[AI Tools Panel]
        D --> D1[Question Solver]
        D --> D2[Cheatsheet Builder]
        D --> D3[Deep Explain]
        D --> D4[Quiz Generator]
    end

    subgraph Backend["Backend (api/)"]
        E[FastAPI Server<br>api/server.py] --> F[RAG Engine]
        E --> G[AI Tools Router]
        F --> H[ChromaDB<br>Vector Search]
        F --> I[BM25<br>Text Search]
        G --> J[NVIDIA NIM<br>Kimi-k2.6]
        G --> K[Parallel Engine<br>3-Agent Synthesis]
    end

    subgraph Data["Data Layer"]
        L[68 PDFs]
        M[gtu_chunks JSON]
        N[data.json Resources]
        O[subjects_master.json]
    end

    B -- "fetch('/api/...')" --> E
    H --> M
    I --> M
    C --> N
    F --> L
    E --> O
```

> [!IMPORTANT]
> The key architectural decision: **Keep the frontend as vanilla HTML/CSS/JS** (no React/Next.js migration). Add a **FastAPI backend** that serves as the bridge between the portal and your existing AI infrastructure.

---

## 4. Detailed Implementation: Phase 1

### 4.1 — FastAPI Backend (`api/server.py`)

**Purpose:** Single API server that serves the portal, handles AI requests, and connects to your existing vector/BM25 indexes.

**New files to create:**

```
portal/
├── index.html          (update: add AI tools UI)
├── styles.css          (update: add AI panel styles)
├── app.js              (update: add AI tool interactions)
├── data.json           (existing)
api/
├── server.py           ← NEW: FastAPI main server
├── routes/
│   ├── solver.py       ← NEW: AI question solver endpoint
│   ├── cheatsheet.py   ← NEW: Cheatsheet generator endpoint
│   └── explain.py      ← NEW: Deep explain endpoint
├── services/
│   ├── rag_service.py  ← NEW: RAG retrieval (wraps ChromaDB + BM25)
│   └── ai_service.py   ← NEW: Wraps NvidiaClient for web API use
└── requirements.txt    ← NEW: FastAPI, uvicorn, chromadb, etc.
```

**Key endpoints:**

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/` | Serve portal `index.html` |
| `POST` | `/api/solve` | AI Question Solver — accepts question, returns step-by-step answer |
| `POST` | `/api/cheatsheet` | Generate exam-ready cheatsheet for a topic |
| `POST` | `/api/explain` | Deep explain with 3 styles (Easy / Intuitive / Deep) |
| `POST` | `/api/quiz` | Generate quiz questions from a topic |
| `GET` | `/api/subjects` | Return subjects master data |
| `GET` | `/api/resources` | Return filtered resources from `data.json` |

**Example — `/api/solve` endpoint logic:**

```python
@router.post("/api/solve")
async def solve_question(request: SolveRequest):
    # 1. RAG: Retrieve relevant chunks from ChromaDB
    context = rag_service.retrieve(request.question, top_k=5)
    
    # 2. Build prompt with GTU context
    prompt = f"""You are a GTU exam expert for Sem 4 CE.
    Using the following study material context:
    {context}
    
    Solve this question with GTU marking scheme (step-by-step):
    {request.question}
    
    Subject: {request.subject}
    Marks: {request.marks}"""
    
    # 3. Run through Parallel Synthesis (3 agents)
    results = await parallel_engine.generate(prompt)
    final = await synthesizer.synthesize(results)
    
    return {"answer": final, "sources": context_sources}
```

### 4.2 — AI Question Solver (Frontend)

**What it does:** Student types a GTU question → AI returns a step-by-step answer graded to GTU marking standards, using your 68 PDFs as context via RAG.

**UI addition to `index.html`:**
- A floating "🧠 AI Tools" button in the bottom-right corner
- Clicking it opens a slide-in panel with tabs: **Solver | Cheatsheet | Explain | Quiz**
- The Solver tab has: subject dropdown, marks selector (3/4/7), question textarea, and a "Solve" button

**Frontend flow:**
```
Student types question → fetch('/api/solve', {question, subject, marks})
                              ↓
                    FastAPI receives request
                              ↓
                    RAG retrieves top-5 chunks from ChromaDB
                              ↓
                    Parallel Engine (3 agents) generates answer
                              ↓
                    Synthesizer merges into final GTU-standard answer
                              ↓
                    Response rendered as formatted markdown in panel
```

### 4.3 — AI Cheatsheet Generator (Frontend)

**What it does:** Student selects a subject + topic → AI generates a concise, exam-ready cheatsheet with key formulas, definitions, and diagrams described textually.

**Prompt strategy:**
```
Generate a GTU exam cheatsheet for:
Subject: {subject}
Topic: {topic}
Format: 
- Key Definitions (2-3 lines each)
- Important Formulas
- Comparison Tables (if applicable)
- Common GTU Questions on this topic
- Quick Memory Tricks
```

### 4.4 — Smart Resource Viewer Enhancement

**What it does:** When a student clicks "Download" on a resource card, instead of just downloading, they get an option to **"View Summary"** — which uses RAG to pull the relevant chunks and display an AI-generated summary of that specific paper/resource.

---

## 5. Detailed Implementation: Phase 2

### 5.1 — AI Deep Explain (3 Styles)

Inspired by GPAI's triple explanation. Student enters a concept, picks a style:

| Style | Prompt Strategy | Target |
|-------|----------------|--------|
| **🟢 Easy** | "Explain like I'm 12, use everyday analogies" | Quick understanding |
| **🟡 Intuitive** | "Explain the core intuition, why it works, with one visual metaphor" | Conceptual clarity |
| **🔴 Deep Dive** | "Full technical explanation with proofs, edge cases, and GTU exam relevance" | Exam mastery |

### 5.2 — Flashcard Generator

- Student selects subject + chapter
- AI generates 10-15 flashcards (question on front, answer on back)
- Rendered as interactive flip-cards in the portal
- Uses the existing chunked data as source material

### 5.3 — Quiz Generator

- Student selects subject + difficulty
- AI generates 5-10 MCQs with explanations
- Interactive quiz UI with score tracking
- Questions sourced from actual GTU paper patterns (using your 29 resources + 68 PDFs)

### 5.4 — Topic Mind Map

- Student enters a subject
- AI generates a hierarchical topic breakdown
- Rendered as an interactive tree/mind-map using a lightweight JS library (e.g., Markmap)
- Data sourced from `gtu_subjects_master.json` key_topics + AI expansion

---

## 6. File-by-File Change Summary

### New Files

| File | Purpose | Priority |
|------|---------|----------|
| `api/server.py` | FastAPI main application, static file serving, CORS | Phase 1 |
| `api/routes/solver.py` | `/api/solve` endpoint | Phase 1 |
| `api/routes/cheatsheet.py` | `/api/cheatsheet` endpoint | Phase 1 |
| `api/routes/explain.py` | `/api/explain` endpoint | Phase 2 |
| `api/routes/quiz.py` | `/api/quiz` endpoint | Phase 2 |
| `api/services/rag_service.py` | ChromaDB + BM25 retrieval wrapper | Phase 1 |
| `api/services/ai_service.py` | Async wrapper around `NvidiaClient` | Phase 1 |
| `api/requirements.txt` | Dependencies | Phase 1 |
| `portal/ai-tools.js` | AI tools panel logic (separate from app.js) | Phase 1 |

### Modified Files

| File | Changes | Priority |
|------|---------|----------|
| [portal/index.html](file:///Users/sagar/Desktop/presnol_rag/portal/index.html) | Add AI tools floating button + slide-in panel HTML | Phase 1 |
| [portal/styles.css](file:///Users/sagar/Desktop/presnol_rag/portal/styles.css) | Add AI panel styles, tab navigation, response formatting | Phase 1 |
| [portal/app.js](file:///Users/sagar/Desktop/presnol_rag/portal/app.js) | Update `fetch()` to use FastAPI instead of static JSON, add "View Summary" to cards | Phase 1 |

### Unchanged Files (Reused As-Is)

| File | How It's Reused |
|------|----------------|
| `src/core/nvidia_client.py` | Wrapped by `api/services/ai_service.py` |
| `src/core/parallel_engine.py` | Called by solver and explain endpoints |
| `src/core/synthesizer.py` | Called by solver for final answer synthesis |
| `gtu_vector_index/` | Loaded by `rag_service.py` for semantic search |
| `gtu_bm25_index/` | Loaded by `rag_service.py` for keyword search |
| `gtu_chunks/` | Source data for RAG retrieval |
| `gtu_subjects_master.json` | Served by `/api/subjects` endpoint |
| `gtu_master_intelligence.json` | Served by `/api/resources` endpoint |

---

## 7. Dependencies

```txt
# api/requirements.txt
fastapi==0.115.0
uvicorn[standard]==0.30.0
chromadb==0.5.0
pydantic==2.7.0
python-multipart==0.0.9
requests==2.32.0
markdown==3.6
```

> [!TIP]
> You do NOT need `streamlit` for the web portal. The existing `app.py` Streamlit app can remain as a standalone tool. The new FastAPI server replaces `python -m http.server` as the portal's host.

---

## 8. Development Workflow

### Step-by-step execution order:

```mermaid
graph LR
    A[Step 1<br>Create FastAPI server] --> B[Step 2<br>Wire up RAG service]
    B --> C[Step 3<br>Build /api/solve]
    C --> D[Step 4<br>Add AI panel to portal HTML]
    D --> E[Step 5<br>Connect frontend to API]
    E --> F[Step 6<br>Add cheatsheet + explain]
    F --> G[Step 7<br>Add quiz + flashcards]
    G --> H[Step 8<br>Polish + deploy]
```

### Running the new system:

```bash
# Instead of: python -m http.server 8000
# You'll run:
cd /Users/sagar/Desktop/presnol_rag
uvicorn api.server:app --reload --port 8000
```

This single command will:
- Serve the portal frontend (static files)
- Handle all `/api/*` AI requests
- Load ChromaDB + BM25 indexes on startup

---

## 9. Risk Assessment

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| NVIDIA API rate limits | Medium | Cache responses, add retry logic with exponential backoff |
| ChromaDB memory usage with 68 PDFs | Low | Already indexed; lazy-load on first query |
| Frontend complexity growing | Medium | Keep AI tools in a separate `ai-tools.js` file |
| Response latency (3 parallel agents) | High | Add streaming responses, show "thinking" animation |
| API key exposure in frontend | N/A | API key stays server-side only in FastAPI |

---

## 10. Success Metrics

| Metric | Phase 1 Target | Phase 2 Target |
|--------|---------------|----------------|
| AI Solver response time | < 10s | < 7s (with caching) |
| Questions answerable via RAG | 70% (Sem 4 CE) | 90% |
| Cheatsheet quality (self-assessed) | Usable for revision | Exam-ready |
| Portal uptime | Works locally | Deployable on Render/Railway |

---

> [!IMPORTANT]
> **Recommended first action:** Create `api/server.py` with the FastAPI skeleton + RAG service. This is the single highest-leverage change because it unlocks ALL the AI features for the frontend. Want me to start building it?
