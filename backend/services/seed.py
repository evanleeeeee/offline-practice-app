from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.subject import Subject

DEFAULT_SUBJECTS = ["数学", "语文", "英语", "计算机"]


def seed_default_subjects(db: Session) -> dict[str, list[str]]:
    created: list[str] = []
    skipped: list[str] = []
    for idx, name in enumerate(DEFAULT_SUBJECTS):
        existing = db.scalar(select(Subject).where(Subject.name == name))
        if existing:
            skipped.append(name)
            continue
        db.add(Subject(name=name, sort_order=idx))
        created.append(name)
    if created:
        db.commit()
    return {"created": created, "skipped": skipped}
