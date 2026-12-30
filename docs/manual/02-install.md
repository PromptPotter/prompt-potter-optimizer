# Install

Five steps. Takes a couple of minutes.

## 1. Get an OpenRouter API key

Sign up at [openrouter.ai/keys](https://openrouter.ai/keys) and create an API key.

OpenRouter is the default LLM provider. If you prefer Groq or OpenAI, see [Environment variables](#environment-variables) below.

## 2. Clone the repo

```bash
git clone https://github.com/PromptPotter/prompt-potter-optimizer.git
cd prompt-potter-optimizer
```

Requires **Python 3.14+**.

## 3. Create `.env`

Create a file called `.env` in the repo root, containing:

```
OPENROUTER_API_KEY=your_key_here
```

If no key is set, `python -m promptpotter new` offers to write it for you on first run.

## 4. Install

```bash
pip install -e ".[all]"
```

Not developing on it? `pip install "promptpotter[all]"` instead, and skip step 2. The package is on [PyPI](https://pypi.org/project/promptpotter/), each release on [GitHub](https://github.com/PromptPotter/prompt-potter-optimizer/releases/latest).

The prompts that generate and critique each round are in [`potter/pipeline.yaml`](../../promptpotter/assets/optimizers/potter/pipeline.yaml), those that frame the task at check-in in [`checkin/pipeline.yaml`](../../promptpotter/assets/checkin/pipeline.yaml).

## 5. Reload Claude Code

If Claude Code was already open, **reload your session or restart VS Code now** — otherwise it won't see the `/potter-run` skill that ships with the repo.

## Done

Next: [Your first campaign](03-first-campaign.md).

---

## Environment variables

`.env` holds keys, never a model. Every key it may hold is listed in `.env.example`; the ones a first install meets:

| Variable | When required |
|----------|---------------|
| `OPENROUTER_API_KEY` | using OpenRouter (default) |
| `GROQ_API_KEY` | using Groq |
| `OPENAI_API_KEY` | using OpenAI |
| `ANTHROPIC_API_KEY` | the `dbllmbench` connector's writer on `provider: anthropic` |
| `TERMNORM_ENDPOINTS` | the `termnorm` connector: its backends by name, as a dataset's `pipeline.endpoint` names one (locally `{"local": "http://127.0.0.1:8000"}`) |
| `TERMNORM_TOKEN` | the `termnorm` connector, where its backend requires auth |
| `N8N_HARNESS_ENDPOINTS` | the `n8n` connector: its eval-harness webhooks by name |
| `N8N_WEBHOOK_SECRET` | the one secret every n8n webhook the app calls checks (the harness, the new-account forward, the trail), sent as `X-Webhook-Secret` |
| `TRACE_VIEWERS` | sending your own runs' traces to `langfuse` or `mlflow` ([how](../operations/observability.md)); unset, none leaves, whatever keys are set |

**Which key pays.** A campaign files its keys when it starts: for each provider the account's default, else the box's
(`.env`), and `config.keys` names another for all of it or for a part. It pays on those until
`python -m promptpotter resume --keys openrouter=openrouter/team`, or the page's Resume, names another.
