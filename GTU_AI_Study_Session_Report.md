# GTU AI Study Portal - Session Report

**Date:** May 10, 2026
**Session Duration:** ~45 minutes
**Output:** Implementation Plan for GTU Sem 4 CE AI Study Portal

---

## Table of Contents

1. [Session Overview](#session-overview)
2. [Research & Analysis](#research--analysis)
3. [Key Technologies Explored](#key-technologies-explored)
4. [Feature Requirements](#feature-requirements)
5. [Technical Implementation Plan](#technical-implementation-plan)
6. [Project Configuration](#project-configuration)
7. [Next Steps](#next-steps)

---

## Session Overview

The user (Sagar, GTU Sem 4 CE student) wanted to build an AI-powered study portal for GTU students. Through the session, we explored multiple AI education platforms and technologies to create a comprehensive implementation plan.

**Initial Request:** Build a website where GTU Sem 4 CE students can get all study materials including notes, textbooks, syllabus, PYQs.

**Refinement:** After legal/ethical concerns about scraping, the project evolved into building a student-contributed study platform with advanced AI features inspired by GPAI.app, Google Learn Your Way, and Agent Lightning.

---

## Research & Analysis

### 1. Antigravity IDE Issue

**Issue:** "Agent execution terminated due to error"
**Analysis:** Could not locate antigravity project in workspace. Common causes include:
- API key issues (expired quota)
- Agent configuration errors
- Network connectivity problems
- Resource limits

**Result:** Unable to fix directly - requires more context from user.

---

### 2. Gemma 4 Core Logic Analysis

**Research Question:** How does Gemma 4 work to implement similar features?

**Core Concepts Identified:**

| Concept | Description | Implementation |
|---------|-------------|----------------|
| **RAG** | Retrieval Augmented Generation - retrieve relevant context from documents, feed to LLM | Chunk docs → Embed → Store in vector DB (Chroma/FAISS) → Query time retrieve top-k → send as context |
| **Agentic Loop** | Multi-step reasoning: think, act, observe, repeat | While loop with tool execution |
| **Function Calling** | LLM decides when to call functions (grading, scheduling, Q generation) | Define function schemas → parse calls → execute → feed back |
| **System Prompt Engineering** | Define persona, behavior rules with few-shot examples | Set "You are a Hinglish tutor for GTU students" |

---

### 3. Khoj vs NotebookLM Comparison

**Research Question:** Is Khoj an alternative to NotebookLM?

| Feature | Khoj | NotebookLM |
|---------|------|-------------|
| Open Source | ✅ Yes, self-hostable | ❌ No (Google) |
| Offline | ✅ Can run locally | ❌ Cloud only |
| Audio Overviews | ❌ No | ✅ Yes |
| Multi-model | ✅ GPT, Claude, Llama, Gemma, Qwen | ✅ Gemini only |
| Platform | Web, Obsidian, Emacs, Desktop, WhatsApp | Web only |
| Price | Free (self-host) or $10/mo | Free |

**Khoj Best For:** Privacy-focused, developers, self-hosting
**NotebookLM Best For:** Non-tech users, quick setup, audio summaries

---

### 4. Web Scraping Request - Rejected

**Original Request:** "webscrap all this study material from website which provide study material"

**Decision:** Cannot help with this request due to:
1. **Copyright Violation** - Most textbooks/notes are copyrighted
2. **ToS Violation** - Most educational sites prohibit scraping
3. **Legal Risk** - Could expose user to lawsuits

**Alternative Solution Provided:** Build a student-contributed sharing platform (legitimate, sustainable)

---

### 5. Google Learn Your Way Deep Dive

**Source:** learnyourway.withgoogle.com (Google Labs experiment)

**Core Features:**
1. **Personalization** - Adapts content to grade level + interests
2. **Multiple Representations** - Converts textbook into:
   - Immersive text with embedded questions
   - Narrated slides
   - Audio lessons (AI teacher + student dialogue)
   - Mind maps
   - Quizzes with feedback

**How It Works:**
1. User selects grade level + interests (e.g., sports, music)
2. AI rewrites content at reading level using those interests
3. Generates multiple learning formats from same material

**Research Results (60 students, ages 15-18):**
- 11% higher on retention tests vs standard PDF reader
- 93% want to use it for future learning
- 100% felt more comfortable taking assessments

**Tech Stack:**
- Powered by LearnLM (Google's pedagogy-focused AI model)
- Built on Gemini 2.5 Pro
- Uses dual coding theory (verbal + visual learning)

---

### 6. GPAI.app Deep Analysis

**Source:** gpai.app (by Turing Inc.)

**Core Features:**

| Feature | Description |
|---------|-------------|
| **AI Solver** | Triple-verified answers (GPT-5 + Gemini + Deepseek), step-by-step/humanized/handwritten styles |
| **AI Visualizer** | Generate circuit diagrams, chemical structures, graphs, anatomy illustrations |
| **AI Cheatsheet Builder** | Upload materials → auto-generate exam-ready notes, block editing, version history, PDF export |
| **AI Note** | Auto-summaries, flashcards, quizzes from PDFs, YouTube videos, text |
| **AI Deep Explain** | 3 explanation styles: Easy, Intuitive Essence, Comprehensive Deep Dive + web search |

**Accuracy Mechanism:**
- Triple-verification: runs same query through GPT-5, Gemini, and Deepseek
- Cross-references answers for error-free solutions

**User Statistics (as of Feb 2026):**
- 130K downloads in last 30 days
- Top 500 apps ranking
- 4.03 rating on Play Store

---

### 7. Microsoft Agent Lightning Analysis

**Source:** github.com/microsoft/agent-lightning

**What It Does:**
A framework for RL (Reinforcement Learning) based training of AI agents with almost ZERO code changes.

**Core Features:**
- Works with ANY agent framework (LangChain, AutoGen, OpenAI Agent SDK, CrewAI)
- RL-based optimization
- Automatic Prompt Optimization
- Multi-agent system optimization

**Architecture:**
```
Agent runs normally → Lightning traces every prompt/tool call/reward
                           ↓
                    LightningStore (central hub)
                           ↓
              Algorithm reads spans, learns, updates prompts/weights
                           ↓
                   Improved agent performance
```

**How It Can Optimize Your Platform:**

| Learn Your Way Feature | What Agent Lightning Can Optimize |
|------------------------|-----------------------------------|
| Content Personalization | Better grade-level adaptation, improved interest matching |
| Quiz Generation | Higher quality questions, better difficulty calibration |
| Mind Map Creation | Improved concept linking, better structure |
| Audio Lessons | Better explanations, improved pacing |
| Explanation Styles | Optimize for "Easy", "Intuitive", "Deep" outputs |

---

## Feature Requirements

Based on research, the user approved the following feature set:

### MVP Features (Phase 1)
- Study Material Library (student upload/search/download)
- AI Question Solver (triple-verified answers)
- AI Cheatsheet Builder
- Subject-wise Navigation (Sem 4 CE subjects)

### Advanced AI Features (Phase 2)
- Learn Your Way (content personalization)
- AI Visualizer (diagram generation)
- AI Note (summaries, flashcards, quizzes)
- AI Deep Explain (multiple explanation styles)

### Agent Lightning (Phase 3 - Optional)
- RL-based optimization
- Prompt optimization
- Multi-agent training

---

## Technical Implementation Plan

### Project Configuration

| Parameter | Value |
|-----------|-------|
| Project Name | GTU AI Study Portal |
| Target Audience | GTU Sem 4 CE Students |
| Tech Stack | Next.js + FastAPI |
| Timeline | MVP in 2-3 weeks |

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Next.js)                       │
├─────────────────────────────────────────────────────────────────┤
│  /dashboard  │  /ai-tools  │  /materials  │  /learn  │  /profile│
└──────────────┴──────────────┴──────────────┴─────────┴──────────┘
                                    │
                              ┌─────▼─────┐
                              │  API GW   │
                              │ (FastAPI) │
                              └─────┬─────┘
               ┌────────────────────┼────────────────────┐
               │                    │                    │
        ┌──────▼──────┐    ┌───────▼───────┐    ┌──────▼──────┐
        │  AI Engine  │    │ Material      │    │  User       │
        │  (NVIDIA/   │    │ Service       │    │  Service    │
        │   OpenAI)   │    │               │    │             │
        └──────────────┘    └───────────────┘    └─────────────┘
               │
        ┌──────▼──────────────────────────────────────────────┐
        │              AGENT LIGHTNING LAYER (Optional)       │
        └─────────────────────────────────────────────────────┘
```

### Tech Stack

**Frontend:**
- Next.js 14+ (App Router)
- Tailwind CSS
- Shadcn/UI
- React Query + Zustand

**Backend:**
- FastAPI (Python)
- OpenAI/Anthropic SDK
- NVIDIA NIM
- ChromaDB
- SQLAlchemy + SQLite
- Pydantic

### GTU Sem 4 CE Subjects (Existing Data)

| Subject | Code | Credits |
|---------|------|---------|
| Operating System | 3140702 | 4 |
| Object Oriented Programming using Java | 3140705 | 5 |
| Computer Organization & Architecture | 3140707 | 4 |
| Discrete Mathematics | 3140708 | 4 |
| Principles of Economics and Management | 3140709 | 3 |
| Numerical Methods and Software Analysis | 3140706 | 3 |

### Timeline

| Week | Focus | Deliverables |
|------|-------|--------------|
| Week 1 | Foundation | Auth, Material upload, Search, Subject navigation |
| Week 2 | AI Features | Solver, Cheatsheet, Visualizer, Note features |
| Week 3 | Polish | Learn Your Way, Multi-format output, Deployment |

---

## Existing Project Assets

The workspace already contains:

1. **GTU Subjects Master Data** (`gtu_subjects_master.json`) - Sem 4 CE subjects
2. **Crawled Materials** (`gtu_master_intelligence.json`) - 50+ resources with metadata
3. **Study Materials** (`sem4/study_material/`) - 50+ PDF files
4. **AI Chat App** (`app.py`) - Streamlit app with NVIDIA NIM integration
5. **Vector Index** (`gtu_vector_index/`) - ChromaDB with embedded chunks
6. **BM25 Index** (`gtu_bm25_index/`) - Full-text search index

### Current AI Architecture (app.py)

The existing app uses:
- **Model:** Kimi-k2.6 via NVIDIA NIM
- **Architecture:** Parallel Synthesis
- **Agents:** Strict Examiner, Logic Specialist, Student Advocate
- **Synthesis:** Final answer from 3 parallel perspectives

---

## Next Steps

1. **Initialize Project** - Create Next.js + FastAPI project structure
2. **Setup Authentication** - User registration/login
3. **Build Material System** - Upload, search, download
4. **Integrate AI Features** - Solver, Cheatsheet, Visualizer
5. **Implement Learn Your Way** - Personalization engine
6. **Add Agent Lightning** - Optional RL optimization
7. **Deploy** - Vercel + Railway/Render

---

## Appendix: Key Resources

- **Learn Your Way:** https://learnyourway.withgoogle.com/
- **GPAI:** https://gpai.app/
- **Agent Lightning:** https://github.com/microsoft/agent-lightning
- **Khoj:** https://khoj.dev/
- **NotebookLM:** https://notebooklm.google.com/

---

*Report generated on May 10, 2026*
*Session conducted via OpenCode AI Assistant*