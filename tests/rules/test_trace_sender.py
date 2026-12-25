"""Where a run's trace goes (`infrastructure/projections/trace_sender.py`): only to a viewer named, or prompts and
rows leave the machine with no error and no way to call them back."""

import pytest

from promptpotter.config.settings import settings
from promptpotter.infrastructure.projections.trace_sender import viewer_projections


def test_keys_alone_send_nothing() -> None:
    with pytest.MonkeyPatch.context() as patched:
        for name in ("LANGFUSE_HOST", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "MLFLOW_TRACKING_URI"):
            patched.setattr(settings, name, "http://left.over")
        for named, sent in (((), 0), (("mlflow",), 1), (("langfuse", "mlflow"), 2)):
            patched.setattr(settings, "TRACE_VIEWERS", named)
            assert len(viewer_projections()) == sent, (
                f"TRACE_VIEWERS={named} sends each run to another count of viewers"
            )
