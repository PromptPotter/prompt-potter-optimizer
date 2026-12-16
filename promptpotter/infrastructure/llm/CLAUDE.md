# infrastructure/llm/ — LLM clients

## LLM client

- **Clients are `ProviderSpec` instances, never subclasses** (`openai_compat.py::OpenAICompatibleClient`). <!-- probe: git grep -cE "class \w+\(OpenAICompatibleClient\)" -- promptpotter/*.py == 0 --> Every attempt ends as a `SendOutcome` settled by `Admission.close`, never a status classified at the call site: a failed one raises `send_failure.py::FailedSendError` carrying it, the category every caller reads.
- **The hold door refuses only where settled spend leaves no room** (`spend_book.py::SpendBook.reading`, the one def the door, the wait and the planner's phase read): a send held out by other sends' holds waits for the book's next write BEFORE it takes a ticket or a slot (`room`), never inside one; a hold is the worst case its node's caps declare.
- **Provider selection is always EXPLICIT** (`registry.get_llm_client`, from the node's `config.provider`): no auto-detect, no env fallback. <!-- probe: git grep -cE "os\.environ|getenv" -- promptpotter/infrastructure/llm/registry.py == 0 -->
- The payer is resolved per cell by `wallet.py::sending_key`.
- **`provider` is the GATEWAY, `route_order` the HOST behind it**, set in the dataset overlay and named as the gateway reads it off `served_by`; it is in `hash_call` (it changes who answers) and in `PARAM_FORBIDDEN_KEYS` (a cost lever, never a search axis).
- **What a model ACCEPTS and what we MEASURED are two tables, composed, never merged** (`capabilities.py`, a `model_catalogue.py::CatalogueRow`'s `profile`): measured evidence narrows the claim and never widens it, and a price is no layer of it. **A model is one catalogue row, read through `model_row`**: the shipped `assets/model_catalogue.yaml` under the host's `<data root>/model_catalogue.yaml`, per section; its `accepts` lies over the install's fetched card, its `rate` is `pricing.py`'s alone. An absent answer is `None` and renders UNKNOWN, never unsupported; a CAMPAIGN narrowing intersects.
- **`PipelineSchema.param_options` applies the model's answer for the ENGINE; the SCREEN must not apply it** <!-- probe: git grep -cE "param_options\(" -- promptpotter/presentation/*.py == 0 -->: `NodeConfigParam.permitted` is the campaign's declaration, emitted straight back.
- **`LLMResponse.reasoning` is strictly analytical**: never a gate, metric, validator, scorer or cache key.
