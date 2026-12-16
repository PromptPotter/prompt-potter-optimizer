# Decision 8 probe (throwaway, reverted): SpendBucket's mark as a field in place of its two token counts.
EDITS = [
("promptpotter/domain/spend_rollup.py",
 "    unpriced_tokens: int = 0\n\n    incurred_usd: float = 0.0\n",
 "    unpriced_parts: int = 0\n\n    incurred_usd: float = 0.0\n"),
]
