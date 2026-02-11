# AI Debate Framework

**What happens when you stop trusting one AI answer and make two models argue instead?**

This is a proof of concept that puts AI models head-to-head. Ask a question, and see the difference between getting one answer, getting multiple answers, and making models actually debate each other.

The debate approach consistently wins on complex questions. Not by a little — by a lot.

## What It Does

Three ways to get an AI answer, side by side:

| Approach | How It Works | Best For |
|----------|-------------|----------|
| **Single Prompt** | One model, one answer | Simple questions |
| **Council AI** | 4 models answer independently, a judge picks the best | When you want options |
| **Debating AI** | 2 models argue Pro vs Con, then synthesize a consensus | Complex questions with real trade-offs |

There's also a **Meta Review** panel — a 4th AI evaluates all three approaches, rates them 1-10, and declares a winner.

The key technique in the debate is **steel-manning**: each model has to present the opponent's argument in its strongest form before critiquing it. No strawmen. No cheap shots.

## Supported Models

- **Claude 4.5** — Sonnet and Opus
- **Gemini 3** — Flash and Pro

Bring your own API keys. Nothing is stored or sent anywhere except directly to Anthropic and Google's APIs.

## Quick Start

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/ai-debate-framework.git
cd ai-debate-framework

# Install dependencies
pip install -r requirements.txt

# Run it
python app.py
```

Open `http://localhost:5000`, enter your API keys, and start experimenting.

## How It Works

**Single Prompt** — Straightforward. Pick a model, ask a question, get an answer.

**Council AI** — Configure 4 agents (same or different models). Each answers independently. A 5th judge model reads all four and picks the winner.

**Debating AI** — Configure 2 agents on opposite sides. Round 1: initial arguments. Round 2+: each agent reviews the other's response, acknowledges valid points, and refines their position. Final step: consensus synthesis combining the best from both sides.

## Project Structure

```
├── app.py                              # Flask backend with all API endpoints
├── requirements.txt
├── src/
│   └── services/
│       ├── llm_service.py              # Unified interface for Claude + Gemini
│       ├── council_orchestrator.py     # 4 agents + judge logic
│       └── debate_orchestrator.py      # Pro vs Con debate + consensus
├── static/
│   ├── css/style.css                   # UI styling
│   └── js/app.js                       # Frontend logic
└── templates/
    └── index.html                      # Main interface
```

## API Keys

This is BYOK (Bring Your Own Key). You'll need:

- **Anthropic API key** — [console.anthropic.com](https://console.anthropic.com/)
- **Google API key** — [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

Keys are entered in the browser and held in your Flask session only. They're never persisted to disk.

## Why Debate?

When you ask one AI a question, you're limited by what you know to ask. The AI answers your question but can't tell you what you forgot to consider.

Two different models trained on different data catch different things. Put them in opposition and gaps surface, hallucinations get caught, and blind spots get exposed. The synthesized answer after a debate is consistently more complete and more accurate than any single response.

For simple factual questions, single prompting is fine. For complex decisions with real trade-offs, debate produces better results.

## License

MIT
