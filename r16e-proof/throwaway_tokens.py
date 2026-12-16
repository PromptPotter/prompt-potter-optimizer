# A proof 1: delete InnerCellFacts.tokens (and its report key) in the working tree.
import pathlib
p = pathlib.Path("promptpotter/domain/l4/inner_facts.py"); s = p.read_text()
s2 = s.replace('    tokens: int | None = Field(description="Tokens used, cumulative across attempts; reporting only, as `sent_usd`")\n', '')
assert s2 != s; p.write_text(s2)
p = pathlib.Path("promptpotter/domain/l4/proxies.py"); s = p.read_text()
for a in ('    "tokens": "tokens",\n', '        tokens=result.spend.total_tokens_used,\n', '    "cost",\n    "tokens",\n'):
    assert a in s, a
s = s.replace('    "tokens": "tokens",\n', '').replace('        tokens=result.spend.total_tokens_used,\n', '').replace('    "cost",\n    "tokens",\n', '    "cost",\n')
p.write_text(s)
