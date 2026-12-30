"""The export's printed request (`application/views/render/export.py`)."""

import json
import shlex

from promptpotter.application.views.render.export import curl_text, preset_text
from promptpotter.domain.export import SentRequest


def test_a_printed_request_reads_back_as_the_one_stored() -> None:
    # One lost backslash still answers, from another prompt than the one measured.
    prompt = "'it''s' \"so\"\n\\n \\\\ \\' C:\\new\\u0041\t{{column}} {x} $HOME `id` !! ROW TEXT — é 漢字 🧪 العربية"
    turns = [{"role": "system", "content": prompt}, {"role": "user", "content": "ROW TEXT"}]
    sent = SentRequest(address="https://openrouter.ai/api/v1/x", key_variable="KEY", body={"messages": turns})
    for text in (curl_text(sent), preset_text(sent, "a-c1-1")):
        *command, body = shlex.split(text, comments=True)
        assert command[:3] == ["curl", "-X", "POST"]
        assert json.loads(body) == sent.body
        assert text.isascii() and "'" not in body and "\\\\" not in body
