# rt-request: a finished prompt as one stored request, printed as a curl command

Base: `1501d17ead` on `origin/base/roots41`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/connectors/direct.py`, `infrastructure/llm/openai_compat.py::sent_request`, `domain/export.py`, `application/bench/export.py`, `application/views/render/export.py`, `domain/read_inputs.py::CycleExportInput`, the page's copy menu.

**The operator, 28 December:** there must be a way to get something like a finished workflow, to run or paste somewhere, "while not having to maintain that text ourselves". So: no Python text and no n8n text of ours, nothing installed. Every tool with an "import cURL" (n8n, Bruno, Dify, Langflow, Postman-like clients, curlconverter for some 25 languages) takes one command, and OpenRouter can store that same request under a name.

**What to build**
1. `export.json` gains one field, `request`: the address, the name of the key's variable, and the body exactly as our own sender sends it for the best prompt, with `ROW TEXT` where the row stands. It is `sent_request`'s value, asked of the connector that answers the rows; never a second builder of the body. A connector that makes no such single call has none (null).
2. `--tier curl` prints it as one command. `--tier preset` prints the same command to `https://openrouter.ai/api/v1/presets/<name>/chat/completions` with `$OPENROUTER_MANAGEMENT_KEY`; the name carries the dataset and the candidate (`canteen-portions-c3-2`), because storing under a used name replaces what every live tool sends from then on. PromptPotter never sends that call and never asks for that key; one line under the command says that the person runs it with their own, and that `@preset/<name>`, typed as the model's name, is the whole setup afterwards.
3. Both are rows of the one list `EXPORT_TIER_INFO`, so the terminal, the API, the page's copy menu and a chat host get them on the channel they have.
4. Where a plain call is not what ran (several steps, another backend, an agent, a provider our client does not speak), both refuse in words and name what to take instead: "This run answered each row in 4 steps on termnorm. One call would answer differently. Take the prompts (`--tier prompt`) and the settings (`--tier deploy`) into that program." `preset` also refuses a provider that is not OpenRouter.

**The printed form, tried on 28 December:** `curl -X POST <address> -H "Authorization: Bearer $OPENROUTER_API_KEY" -H 'Content-Type: application/json' -d '<body>'`. Keep `-X POST` (Dify reads the call as GET without it). The body is plain ASCII, with `'` as `\u0027` and `\` as `\u005c`: curl in Git Bash on Windows sent "—" as another byte, one parser strips only the outer quotes, the fish shell halves `\\`. PowerShell 5.1 and cmd do not take the inline body: do not offer it for them.

**Say honestly:** the same request, not a promise of the same words (a seed does not guarantee them, a gateway picks a host). The run re-asks a broken reply; the command does not. `usage: include` in the body is deprecated at OpenRouter and without effect: read whether our bills still need it, and drop it from every send if not.

**One check, about a dozen lines, the standard library only:** split the printed command as a shell would, read the body back, compare it with the stored request, on a prompt full of quotes, line breaks, backslashes, braces and other alphabets. No other test.

**Look out for:** a prompt that holds `ROW TEXT` itself; a row whose text the dataset joins from several columns, or fills into the prompt's own slots (say what stands where); worked examples; the answer's schema, which stands in the body twice, in the system message and as `response_format`; the live `export.json`, written again at every crown; the artifact's version, which an added field does not raise; an old run, whose `export.json` has no request: the two forms say so.

**Size.** At most 60 package lines and one type; say what it replaces. No optimizer's request, decision or key moves, unless `usage: include` goes, and then say which.

**Rules.** No line in `CHANGELOG.md`; the manual's page on the output gets the two forms in two lines. You write no judge: name lines that must change as a patch file beside the report. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 50 lines, first the two commands as printed for one offline run.
