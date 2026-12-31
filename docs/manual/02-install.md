# Install

You need **Python 3.14+** and an API key from [openrouter.ai/keys](https://openrouter.ai/keys). To use Groq or OpenAI instead, see [Environment variables](#environment-variables).

## 1. Install the package

```bash
python --version          # 3.14 or newer
pip install "promptpotter[all]"
```

On an older Python, pip installs an old PromptPotter without a word. `python -m promptpotter --version` prints the one you have; where it prints an error instead, that is an old one: install Python 3.14 and start again.

## 2. Give it your key

The first `python -m promptpotter new` in a terminal asks for your OpenRouter key and keeps it in a file called `.env`; it says where. To set a key yourself, put it in that file or in your shell:

```
OPENROUTER_API_KEY=your_key_here
```

Next: [Your first campaign](03-first-campaign.md).

---

## Connect Claude

Claude can start, watch and explain runs through `promptpotter mcp`. Do steps 1 and 2 first: Claude is never asked for the key.

**Claude Code**, once, in a terminal:

```bash
claude mcp add --scope user promptpotter -- promptpotter mcp
```

**Claude Desktop**: Settings → Developer → Edit Config, add this, restart the app:

```json
{"mcpServers": {"promptpotter": {"command": "/full/path/to/promptpotter", "args": ["mcp"]}}}
```

This prints the full path (in the file, double each `\` on Windows). Claude Code needs it too where you installed into a virtual environment:

```bash
python -c "import shutil; print(shutil.which('promptpotter'))"
```

## To change the code

Clone it instead of installing it: [`CONTRIBUTING.md`](../../CONTRIBUTING.md) has the lines. `.env` then sits in the clone, and Claude Code opened there has the `/potter-run` skill, which launches and explains runs.

## Environment variables

`.env` holds keys, never a model. Every key it may hold is listed in [`.env.example`](../../.env.example); the ones a first install meets:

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
