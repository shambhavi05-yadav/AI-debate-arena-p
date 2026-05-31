# 🎤 AI Debate Arena

Two AI debaters (ARIA and NEXUS) argue any topic you give them.
A third AI judge scores every round, detects logical fallacies, and declares a winner.

## Setup (5 minutes)

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Add your API key**
- Open `.env`
- Replace `your_api_key_here` with your actual Anthropic API key
- Get a key at: https://console.anthropic.com/

**3. Run the debate!**
```bash
python main.py
```

## Project Structure

```
debate_arena/
├── main.py        # Main debate runner + terminal UI (rich)
├── debater.py     # ARIA (FOR) and NEXUS (AGAINST) agents
├── judge.py       # Judge agent — scoring + fallacy detection
├── state.py       # Tracks conversation history, scores, rounds
├── .env           # Your API key (never commit this!)
└── requirements.txt
```

## Try these fun topics
- "Pineapple belongs on pizza"
- "AI will replace all programmers"
- "Cats are better than dogs"
- "Social media does more harm than good"
- "Online classes are better than offline classes"

## Day-by-Day Build Plan

| Day | What to build |
|-----|---------------|
| Day 1 ✅ | Debater personas + opening arguments + scoring |
| Day 2 | Multi-round rebuttal loop + state management |
| Day 3 | Judge agent + fallacy detection |
| Day 4 | Final verdict + rich terminal output polish |
| Day 5 | Streamlit web UI |

## Concepts you'll learn
- **Persona engineering** — system prompts that shape LLM behavior
- **Multi-agent orchestration** — multiple LLMs with different roles
- **Stateful conversation** — passing history between API calls
- **Structured output** — prompting LLM to return JSON
- **LLM-as-evaluator** — one AI judging another's output
