# LangGraph — Reflexion Agent

A research agent built with [LangGraph](https://github.com/langchain-ai/langgraph) that implements the **Reflexion** pattern: it drafts an answer, critiques it, searches the web for supporting evidence, and iteratively revises the response until a quality threshold is reached.

---

## How it works

The agent receives a topic from the user and runs it through a stateful graph loop:

1. **Draft** — GPT-4o produces an initial ~250-word answer and self-critiques it, generating search queries to improve the response.
2. **Execute tools** — The agent runs the suggested queries against the Tavily Search API and collects results.
3. **Revise** — GPT-4o rewrites the answer using the search results, adds numerical citations, and generates new search queries for further improvement.
4. **Loop** — Steps 2–3 repeat up to `MAX_ITERATIONS` times. After that the final answer is returned.

---

## Graph

```mermaid
%%{init: {'flowchart': {'curve': 'linear'}}}%%
graph TD
    __start__((__start__)):::first
    draft([draft])
    execute_tools([execute_tools])
    revise([revise])
    __end__((__end__)):::last

    __start__ --> draft
    draft --> execute_tools
    execute_tools --> revise
    revise -.->|count_tool_visits <= MAX_ITERATIONS| execute_tools
    revise -.->|count_tool_visits > MAX_ITERATIONS| __end__

    classDef first fill-opacity:0,stroke-dasharray:5
    classDef last fill:#bfb6fc
```

| Node | Role |
|---|---|
| `draft` | Initial answer + self-critique via `AnswerQuestion` tool |
| `execute_tools` | Runs Tavily searches for each suggested query |
| `revise` | Revised answer with citations via `ReviseAnswer` tool |
| `event_loop` | Conditional edge — loops or exits based on iteration count |

---

## Project structure

```
.
├── main.py           # Graph definition and entry point
├── chains.py         # LLM chains: first_responder, revisor
├── tool_executor.py  # Tavily search tool node
├── models.py         # Pydantic models: AnswerQuestion, ReviseAnswer, Reflection
├── pyproject.toml
├── .env              # Template (no secrets)
└── .env.local        # Your local secrets (gitignored)
```

---

## Requirements

- Python 3.9+
- [uv](https://github.com/astral-sh/uv) package manager
- OpenAI API key
- Tavily API key ([free tier available](https://tavily.com))
- LangSmith API key (optional, for tracing)

---

## Local setup

### 1. Clone and install dependencies

```bash
git clone <repo-url>
cd "LangGraph | Reflexion Agent"
uv sync
```

### 2. Configure environment variables

Copy the template and fill in your keys:

```bash
cp .env .env.local
```

Edit `.env.local`:

```env
OPENAI_API_KEY=sk-...
TAVILY_API_KEY=tvly-...

# Optional — LangSmith tracing
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT="AI Agents"
```

### 3. Run the agent

```bash
uv run main.py
```

You will be prompted to enter a topic:

```
Please enter your topic you would like to know about: AI chatbots in e-commerce
```

The agent will print the Mermaid graph diagram, run the Reflexion loop, and output the final revised answer with citations.

---

## Configuration

| Variable | Location | Description |
|---|---|---|
| `_MAX_ITERATIONS` | `main.py` | Number of search-revise cycles (default: `2`) |
| `model` | `chains.py` | OpenAI model used (default: `gpt-4o`) |
| `max_results` | `tool_executor.py` | Max Tavily results per query (default: `5`) |

---

## Dependencies

| Package | Version |
|---|---|
| `langgraph` | ≥ 0.6.11 |
| `langchain` | ≥ 0.3.30 |
| `langchain-openai` | ≥ 0.3.35 |
| `langchain-community` | ≥ 0.3.31 |
| `langchain-tavily` | ≥ 0.2.11 |
| `python-dotenv` | ≥ 1.2.1 |
