"""Freeze one reviewed application per attempt. All writes stay local."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import os
import tempfile
from urllib.parse import urlsplit


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(record, pdf, historical=False):
    job = record["job"]
    if not all(
        isinstance(job.get(field), str) and job[field].strip()
        for field in ("company", "title", "url", "body")
    ):
        raise ValueError("Missing employer, role, URL or job description")
    if not urlsplit(job["url"]).hostname or urlsplit(job["url"]).scheme != "https":
        raise ValueError("Expected an HTTPS job link")
    if not pdf.startswith(b"%PDF-") or digest(pdf) != record.get("resume_sha256"):
        raise ValueError("Resume has changed since form review")
    if historical:
        if not record.get("limitations"):
            raise ValueError("Document limitations of historical imports")
        return
    if record.get("reviewed") is not True:
        raise ValueError("Review the final answers and resume first")
    if not isinstance(record.get("answers"), dict) or not record["answers"]:
        raise ValueError("Record submitted questions and answers")
    for heading in ("answers", "evidence"):
        if not isinstance(record.get(heading), dict) or not record[heading]:
            raise ValueError("Missing " + heading)
        for key, value in record[heading].items():
            if (
                not isinstance(value, str)
                or not value.strip()
                or value.strip().lower() in ("todo", "tbd", "...")
                or not key.strip()
            ):
                raise ValueError("Incomplete field in " + heading)
    for field in ("changes", "gaps", "practice"):
        if not isinstance(record.get(field), str) or record[field].strip().lower() in (
            "",
            "tbd",
            "todo",
            "...",
        ):
            raise ValueError("Missing " + field)


def freeze(root, key, record, pdf, historical=False):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", key):
        raise ValueError("Unsafe key")
    validate(record, pdf, historical)
    directory = Path(root) / key
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        path = Path(tmp) / "packet"
        path.mkdir(mode=0o700)
        snapshot = dict(
            record,
            archived_at=datetime.now(timezone.utc).isoformat(),
            historical=historical,
        )
        (path / "resume.pdf").write_bytes(pdf)
        (path / "application.json").write_text(
            json.dumps(snapshot, indent=2, ensure_ascii=False)
        )
        for f in path.iterdir():
            f.chmod(0o600)
        dest = directory / (
            "attempt-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        )
        path.rename(dest)
    return dest


def verify(path):
    p = Path(path)
    record = json.loads((p / "application.json").read_text())
    validate(record, (p / "resume.pdf").read_bytes(), record["historical"])
    return record


if __name__ == "__main__":
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("key")
    ap.add_argument("review", type=Path)
    ap.add_argument("resume", type=Path)
    args = ap.parse_args()
    packet = freeze(
        "private",
        args.key,
        json.loads(args.review.read_text()),
        args.resume.read_bytes(),
    )
    verify(packet)
    print(packet)
