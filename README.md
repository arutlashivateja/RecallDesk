\# RecallDesk



\*\*AI customer support agent that remembers every customer — powered by Hindsight memory.\*\*



Most support bots treat every ticket like the first time they've met you.

RecallDesk doesn't. It \*\*recalls\*\* who you are, what broke before, and what

already got tried — then \*\*retains\*\* each new exchange so the next one is smarter.



\> The problem



SaaS support agents are stateless. A customer says \*“Same issue again”\*

and the bot replies with a generic checklist, ignoring:



\- who they are and what plan they're on

\- what failed last week and what fix was tried

\- how they want to be contacted



\> Before vs after (with Hindsight memory)



| | Memory OFF | Memory ON |

|---|---|---|

| \*\*Turn 1\*\* — “Payment failed for my company” | Generic: “Please check your card…” | Same on first contact, then \*\*retain\*\* stores Rajesh / Acme / Razorpay ×3 / prefers email |

| \*\*Turn 2\*\* — “Same issue again” | Generic again ❌ | \*“Hi Rajesh — Razorpay failed 3× on Acme’s Enterprise plan last week. Last time UPI worked. Retry with UPI and email you?”\* ✅ |



\> Architecture

### Where Hindsight sits in the code

| Function | Hindsight operation | Purpose |
|---|---|---|
| `recall_context()` | **recall** | 4-way retrieval (semantic, keyword, graph, temporal) before each reply |
| `retain_memory()` | **retain** | Extracts facts from each exchange into typed memory |
| `agent.answer()` | — | Groq (`openai/gpt-oss-120b`) generates the reply with recalled context |

Learn more: [What is agent memory?](https://vectorize.io/what-is-agent-memory) ·
[Hindsight](https://github.com/vectorize-io/hindsight) ·
[Hindsight Cloud](https://hindsight.vectorize.io/)

## Tech stack

- **UI:** Streamlit
- **LLM:** Groq — `openai/gpt-oss-120b`
- **Memory:** Hindsight Cloud (`retain` / `recall` / `reflect`)

## Setup

```bash
pip install -r requirements.txt
# put your keys in .env (see .env.example)
python seed_demo.py          # load demo customer memories
streamlit run app.py         # launch the app
```

## Demo script (60 seconds)

1. Memory **OFF** → "Payment failed for my company" → "Same issue again" → both generic
2. Toggle memory **ON** → "Same issue again" → agent recalls Rajesh, Acme, Razorpay, UPI workaround, email preference
3. Open the "🧠 Hindsight recalled memories" expander → live proof of recall

## Project structure

```
RecallDesk/
├── app.py            # Streamlit UI + memory toggle
├── agent.py          # Groq + Hindsight retain/recall/reflect
├── seed_demo.py      # synthetic customer data seeder
├── requirements.txt
├── .env.example      # config template (no secrets)
└── README.md
```

