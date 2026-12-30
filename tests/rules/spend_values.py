"""Values the money rules and edges share: a remote backend's cells, an account's opening, and a launch asked."""

from promptpotter.domain.job import CampaignLaunch, Job, JobAsked
from promptpotter.domain.money_admit import BackendCells
from promptpotter.domain.records.box import asked_job

# A remote backend's cells, which go out on the box's keys.
_CELLS = (BackendCells("termnorm", "host", priced=True),)


# A grant set on an account opened before any charge: its coupon draws on the whole bill.
_OPENED = "2000-01-01T00:00:00Z"


def _job(job_id: str) -> Job:
    who = {"user_id": "u", "principal_id": "u", "workspace": "projects/w", "holder": CampaignLaunch("d", "machine")}
    unheld = {"hop": None, "command": None, "producer_id": "", "mints": False, "after": (), "granted": None}
    return asked_job(JobAsked.model_validate({"job_id": job_id, "created_at": _OPENED, **who, **unheld}))
