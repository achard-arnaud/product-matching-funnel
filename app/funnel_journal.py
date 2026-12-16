"""Private per-run receipts for the pure ADR-012 evaluator.

This stores neither platform events nor business artifacts. Only trusted
server code may bind scope/run, issue verdicts and restore or purge a stream.
Supply a DB path in the workspace's private directory, never a request path.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path

from app.funnel_gates import CHECKS, STAGES, State, advance, invalidate

_FRONTIERS = {"identity": "account", "evidence": "demand", "offer": "fit",
              "role": "target", "permission": "engagement"}
_COMMAND = ("revision", "event", "stage", "digest", "verdict")
_OK = {"pass", "reviewed", "duplicate", "invalidated", "unchanged"}


def _hash(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def _opaque(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("required reference")
    return value


def _integer(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected nonnegative integer")
    return value


def _verdict(stage, checks):
    """Record typed outcomes only. Never copy free text, untrusted keys or values."""
    if not isinstance(checks, dict):
        return "invalid"
    if checks.get("refusal") is True:
        return "stop"
    required = CHECKS[STAGES.index(stage)]
    if set(checks) != set(required):
        return "invalid"
    return "".join("1" if checks[k] is True else "0" for k in required)


def _apply(state, cmd, seen):
    """Recompute the result of a command. No callbacks or external effects."""
    revision, event, stage, digest, verdict = (cmd[k] for k in _COMMAND)
    _integer(revision)
    for value in (event, digest):
        if not isinstance(value, str) or len(value) != 64 or set(value) - set("0123456789abcdef"):
            raise ValueError("invalid digest")
    if stage not in STAGES:
        raise ValueError("invalid stage")
    if verdict in _FRONTIERS:
        if stage != _FRONTIERS[verdict]:
            raise ValueError("invalid frontier")
    elif verdict == "stop":
        checks = {"refusal": True}
    elif verdict == "invalid":
        checks = {}
    else:
        keys = CHECKS[STAGES.index(stage)]
        if not isinstance(verdict, str) or len(verdict) != len(keys) or set(verdict) - {"0", "1"}:
            raise ValueError("invalid verdict")
        checks = {key: bit == "1" for key, bit in zip(keys, verdict, strict=True)}
    if event in seen:
        return state, "duplicate" if seen[event] == cmd else "event_conflict"
    seen[event] = cmd
    if verdict in _FRONTIERS:
        if revision != len(state.receipts):
            return state, "stale"
        new = invalidate(state, revision, verdict)
        return new, "unchanged" if new == state else "invalidated"
    return advance(state, state.scope, revision, event, stage, digest, checks)


class FunnelJournal:
    """One bounded run. Revision counts state changes, seq counts all attempts."""

    def __init__(self, private_path, scope: str, run_id: str):
        self._scope = _opaque(scope)
        self._stream = _hash(["funnel-v1", scope, _opaque(run_id)])
        self._path = Path(private_path)
        self._path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if self._path.is_symlink():
            raise ValueError("private database must not be a symlink")
        self._path.touch(mode=0o600, exist_ok=True)
        if os.name == "posix" and self._path.stat().st_mode & 0o077:
            raise ValueError("database permissions must be private")
        with self._transaction() as db:
            db.execute("CREATE TABLE IF NOT EXISTS funnel_receipts ("
                       "stream TEXT, seq INTEGER, payload TEXT NOT NULL, PRIMARY KEY(stream, seq))")

    @contextmanager
    def _transaction(self):
        with closing(sqlite3.connect(self._path, timeout=5)) as db, db:
            db.execute("PRAGMA secure_delete = ON")
            db.execute("BEGIN IMMEDIATE")
            yield db

    def _rows(self, db):
        result = db.execute("SELECT payload FROM funnel_receipts WHERE stream=? ORDER BY seq", (self._stream,))
        return [json.loads(payload) for payload, in result]

    def _make(self, state, cmd, seen, cost, timestamp, seq, previous):
        new, reason = _apply(state, cmd, seen)
        if reason in {"duplicate", "event_conflict"}:
            cost = 0
        row = dict(cmd, cost_micros=_integer(cost), timestamp=timestamp, reason=reason,
                   seq=seq, previous=previous)
        row["hash"] = _hash(row)
        return new, row

    def _replay(self, rows):
        state, seen, previous = State(self._scope), {}, self._stream
        try:
            for i, row in enumerate(rows):
                timestamp = row["timestamp"]
                if datetime.fromisoformat(timestamp).tzinfo != timezone.utc:
                    raise ValueError("invalid timestamp")
                cmd = {k: row[k] for k in _COMMAND}
                state, expected = self._make(state, cmd, seen, row["cost_micros"], timestamp, i, previous)
                if expected != row:
                    raise ValueError("receipt integrity error")
                previous = row["hash"]
        except (TypeError, KeyError) as exc:
            raise ValueError("malformed receipt") from exc
        return state, seen, previous

    def _insert(self, db, row):
        db.execute("INSERT INTO funnel_receipts(stream,seq,payload) VALUES(?,?,?)",
                   (self._stream, row["seq"], json.dumps(row, sort_keys=True)))

    def _submit(self, revision, event, stage, digest, verdict, cost):
        cmd = {"revision": _integer(revision), "event": _hash([self._stream, _opaque(event)]),
               "stage": stage, "digest": digest, "verdict": verdict}
        with self._transaction() as db:
            rows = self._rows(db)
            state, seen, previous = self._replay(rows)
            new, row = self._make(state, cmd, seen, _integer(cost), datetime.now(timezone.utc).isoformat(),
                                  len(rows), previous)
            self._insert(db, row)
            return new, row["reason"]

    def advance(self, *, revision, event, stage, digest, checks, cost_micros=0):
        """Bind the upstream version and verdicts. Reuse an ID only for exact retries."""
        if stage not in STAGES:
            raise ValueError("invalid stage")
        token = _hash([self._stream, _opaque(digest), checks])
        return self._submit(revision, event, stage, token, _verdict(stage, checks), cost_micros)

    def invalidate(self, *, revision, changed, event):
        if changed not in _FRONTIERS:
            raise ValueError("invalid dependency")
        return self._submit(revision, event, _FRONTIERS[changed], _hash(changed), changed, 0)

    def load(self) -> State:
        with self._transaction() as db:
            return self._replay(self._rows(db))[0]

    def matches_last_approval(self, digest):
        checks = {"published": True, "hard_gates": True, "positive": True}
        token = _hash([self._stream, _opaque(digest), checks])
        for item in reversed(self.export()["rows"]):
            if item["stage"] == "fit" and item["reason"] == "pass":
                return item["digest"] == token
        return False

    def export(self) -> dict:
        """Private backup only. Integrity hashes are not authentication."""
        with self._transaction() as db:
            rows = self._rows(db)
            self._replay(rows)
            data = {"stream": self._stream, "version": 1, "rows": rows}
            return {**data, "checksum": _hash(data)}

    def restore(self, payload):
        data = dict(payload)
        if (data.pop("checksum", None) != _hash(data) or data.get("stream") != self._stream
                or data.get("version") != 1 or not isinstance(data.get("rows"), list)):
            raise ValueError("invalid run backup")
        with self._transaction() as db:
            if self._rows(db):
                raise ValueError("cannot overwrite an existing run")
            state, _, _ = self._replay(data["rows"])
            for row in data["rows"]:
                self._insert(db, row)
            return state

    def loopback(self, *, requested=False):
        """Only report codes and stages. Human review precedes any BUILD change."""
        incidents = [{"stage": r["stage"], "reason": r["reason"]} for r in self.export()["rows"]
                     if r["reason"] not in _OK]
        if not requested and not incidents:
            return None
        return {"status": "candidate", "review_required": True, "incidents": incidents}

    def purge(self):
        """Authorized retention operation. Does not grant contact permissions."""
        with self._transaction() as db:
            db.execute("DELETE FROM funnel_receipts WHERE stream=?", (self._stream,))
