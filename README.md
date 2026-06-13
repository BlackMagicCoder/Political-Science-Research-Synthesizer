# 🏛 Political Science Research Synthesizer

An AI agent that synthesizes political topics from multiple perspectives — automatically searching the web, analyzing sources, and generating structured research reports.

![App Screenshot](img.png)

---

## Problem

Political research requires gathering and balancing information from competing sources across different ideological and institutional perspectives. Doing this manually is time-consuming and often produces one-sided results. This tool automates the synthesis process so students, analysts, and journalists can get a structured, multi-perspective overview in seconds.

## Target Audience

- Political science students writing research papers or studying for exams
- Policy analysts needing quick background on a legislative debate
- Political journalists looking for a structured overview of a topic before interviewing

---

## Features

### ⚡ Fast Research

Optimized for speed. Single-pass web search → structured poli-sci report.

1. User submits a political research question
2. Web search via DuckDuckGo (5 sources)
3. LCEL chain (ChatPromptTemplate → Gemini → StrOutputParser) generates the report
4. Perspective balance indicator flags which political viewpoint is underrepresented
5. Follow-up question buttons let users drill deeper with one click

### 🧠 Agent Research

Autonomous multi-step reasoning via a LangChain tool-calling agent (`create_agent`, LangChain 1.x).

1. Agent receives the question and a `web_search` tool
2. Decides autonomously which queries to run and how many times
3. Reads results and decides whether more searches are needed
4. Produces a comprehensive structured report when satisfied

| | Fast Research | Agent Research |
|---|---|---|
| Search queries | 1 | 3–6 (autonomous) |
| LangChain pattern | LCEL chain | Tool-calling agent (`create_agent`) |
| Best for | Quick overview | Deep multi-angle analysis |
| Speed | ~10s | ~30–60s |

### 🌐 Perspective Balance Indicator

After every Fast Research report, the tool assesses whether the sources cover left / centre / right perspectives and flags which is underrepresented.

### 🔗 Follow-up Research

Both modes generate 3 specific follow-up research questions based on the report. Each is a clickable button that pre-fills the input and triggers a new search.

### ⬇ Download

Every report can be downloaded as a Markdown file.

---

## Report Structure

Every report follows this political science format:

```markdown
# Summary
Neutral one-paragraph overview.

# Political Context
Historical and institutional background.

# Stakeholder Positions
Who supports / opposes what and why (parties, governments, NGOs).

# Key Arguments
Main lines of debate across perspectives.

# Policy Implications
What the findings mean for governance or legislation.

# Conclusion
Synthesis of the evidence.

# Sources
Numbered list with title and URL.
```

---

## Architecture

```
User question
     │
     ├── ⚡ Fast Research
     │        │
     │        ├─ search_service.py  →  DuckDuckGo (1 query, 5 results)
     │        ├─ prompt_service.py  →  ChatPromptTemplate (poli-sci format)
     │        ├─ llm_service.py     →  LCEL chain: prompt | Gemini | StrOutputParser
     │        ├─ analysis_service.py → Perspective balance check (LLM)
     │        └─ analysis_service.py → Follow-up questions (LLM)
     │
     └── 🧠 Agent Research
              │
              └─ agent_service.py
                       │
                       └─ create_agent(llm, [web_search])  ← LangChain 1.x
                                │
                                ├─ LLM decides query → calls @tool web_search
                                ├─ reads results → decides if more searches needed
                                ├─ repeats autonomously (3–6 iterations)
                                └─ writes final structured report
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Google Gemini (`gemini-3.1-flash-lite`) via `langchain-google-genai` |
| Agent framework | LangChain 1.x — `create_agent`, LCEL chains, `ChatPromptTemplate`, `@tool` |
| Search | DuckDuckGo (`ddgs`) |
| Frontend | Streamlit |
| Language | Python 3.12 |

---

## Project Structure

```text
research-prototype/
│
├── web_app.py              # Streamlit web UI (main entry point)
├── app.py                  # CLI entry point
├── requirements.txt
├── .env.sample
│
└── services/
    ├── llm_service.py      # LLM init + LCEL chain builder
    ├── prompt_service.py   # ChatPromptTemplate definitions
    ├── search_service.py   # DuckDuckGo web search
    ├── agent_service.py    # LangChain tool-calling agent (create_agent)
    ├── analysis_service.py # Perspective balance + follow-up questions
    └── output_service.py   # CLI output formatting
```

---

## Installation

**1. Clone the repository**

```bash
git clone <repo-url>
cd research-prototype
```

**2. Create and activate a virtual environment**

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

Linux / Mac:
```bash
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Set up environment variables**

Copy the sample file and add your API key:

Windows:
```bash
copy .env.sample .env
```

Linux / Mac:
```bash
cp .env.sample .env
```

Edit `.env` and add your Google Gemini API key:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

Get a free key at: [Google AI Studio](https://aistudio.google.com/app/apikey)

---

## Run

```bash
streamlit run web_app.py
```

Open your browser at `http://localhost:8501`.

---

## Example Questions

```text
What are the positions of EU parties on migration policy?
```

```text
What are the main arguments for and against NATO expansion?
```

```text
How do different political parties approach climate change legislation?
```

```text
What is the political debate around universal basic income?
```

```text
Analyze the geopolitical implications of the US-China trade conflict.
```

---

## Troubleshooting

**`GOOGLE_API_KEY` error on startup**
Make sure your `.env` file exists and contains a valid key. Run `cp .env.sample .env` if it is missing.

**Search returns no results**
DuckDuckGo may rate-limit requests. Wait a few seconds and try again, or rephrase the question.

**Agent research takes a long time**
The ReAct agent runs multiple search iterations autonomously. This is expected — it typically takes 30–60 seconds for complex questions.

**`ModuleNotFoundError`**
Make sure the virtual environment is activated and dependencies are installed: `pip install -r requirements.txt`.
