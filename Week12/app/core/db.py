import json
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents(
    id TEXT PRIMARY KEY, name TEXT, sha256 TEXT, chunks INTEGER, pages INTEGER, created_at TEXT);
CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, title TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS messages(
    id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, role TEXT, content TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS runs(
    id TEXT PRIMARY KEY, session_id TEXT, question TEXT, route TEXT, retrieved_count INTEGER,
    top_score REAL, retries INTEGER, model TEXT, prompt_mode TEXT, latency_ms INTEGER,
    validation TEXT, insufficient INTEGER, error TEXT, retrieved_ids TEXT, status_trail TEXT,
    created_at TEXT);
CREATE TABLE IF NOT EXISTS feedback(
    id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, helpful INTEGER, reason TEXT,
    model TEXT, retrieval_ids TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS eval_runs(id TEXT PRIMARY KEY, model TEXT, created_at TEXT, result TEXT);
"""

def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

class Database:
     def __init__(self, path: str):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        with self._lock:
            self._conn.executescript(SCHEMA)

        def _exec(self, sql: str, params: tuple = ()) -> None:
            with self._lock:
                self._conn.execute(sql, params)
                self._conn.commit()

        def _all(self, sql: str, params: tuple = ()) -> list[dict]:
            with self._lock:
                return [dict(r) for r in self._conn.execute(sql, params).fetchall()]
        
        def _one(self, sql: str, params: tuple = ()) -> dict | None:
            rows = self._all(sql, params)
            return rows[0] if rows else None

        def add_document(self, doc_id, name, sha256, chunks, pages) -> dict:
            self._exec(
                "INSERT INTO documents VALUES (?,?,?,?,?,?)",
                (doc_id, name, sha256, chunks, pages, now()),
            )
            return self._one("SELECT * FROM documents WHERE id=?", (doc_id,))

        def list_documents(self) -> list[dict]:
            return self._all("SELECT * FROM documents ORDER BY created_at DESC")

        def get_document_by_hash(self, sha256: str) -> dict | None:
            return self._one("SELECT * FROM documents WHERE sha256=?", (sha256,))

        def delete_document(self, doc_id: str) -> bool:
            exists = self._one("SELECT id FROM documents WHERE id=?", (doc_id,))
            self._exec("DELETE FROM documents WHERE id=?", (doc_id,))
            return exists is not None

        def clear_documents(self) -> None:
            self._exec("DELETE FROM documents")

        def create_session(self) -> str:
            sid = uuid.uuid4().hex[:10]
            self._exec("INSERT INTO sessions VALUES (?,?,?)", (sid, "New chat", now()))
            return sid

        def ensure_session(self, sid: str, title: str) -> None:
            if not self._one("SELECT id FROM sessions WHERE id=?", (sid,)):
                self._exec("INSERT INTO sessions VALUES (?,?,?)", (sid, title[:40], now()))
            elif self._one("SELECT id FROM sessions WHERE id=? AND title='New chat'", (sid,)):
                self._exec("UPDATE sessions SET title=? WHERE id=?", (title[:40], sid))

        def list_sessions(self) -> list[dict]:
            return self._all("SELECT * FROM sessions ORDER BY created_at DESC LIMIT 50")

        def add_message(self, sid: str, role: str, content: dict) -> None:
            self._exec(
                "INSERT INTO messages(session_id, role, content, created_at) VALUES (?,?,?,?)",
                (sid, role, json.dumps(content), now()),
            )

        def get_messages(self, sid: str, limit: int | None = None) -> list[dict]:
            rows = self._all("SELECT role, content, created_at FROM messages WHERE session_id=? "
                            "ORDER BY id", (sid,))
            for r in rows:
                r["content"] = json.loads(r["content"])
            return rows[-limit:] if limit else rows

        def add_run(self, run: dict) -> None:
            self._exec(
                "INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (run["id"], run["session_id"], run["question"], run["route"], run["retrieved_count"],
                run["top_score"], run["retries"], run["model"], run["prompt_mode"], run["latency_ms"],
                run["validation"], int(run["insufficient"]), run["error"],
                json.dumps(run["retrieved_ids"]), json.dumps(run["status_trail"]), now()),
            )

        def get_run(self, run_id: str) -> dict | None:
            r = self._one("SELECT * FROM runs WHERE id=?", (run_id,))
            if r:
                r["retrieved_ids"] = json.loads(r["retrieved_ids"] or "[]")
                r["status_trail"] = json.loads(r["status_trail"] or "[]")
            return r

        def list_runs(self, limit: int = 50) -> list[dict]:
            return self._all(
                "SELECT id, question, route, retries, model, latency_ms, validation, insufficient, "
                "error, created_at FROM runs ORDER BY created_at DESC LIMIT ?", (limit,))

        def add_feedback(self, run_id: str, helpful: bool, reason: str | None) -> bool:
            run = self.get_run(run_id)
            if not run:
                return False
            self._exec(
                "INSERT INTO feedback(run_id, helpful, reason, model, retrieval_ids, created_at) "
                "VALUES (?,?,?,?,?,?)",
                (run_id, int(helpful), reason, run["model"], json.dumps(run["retrieved_ids"]), now()),
            )
            return True

        def feedback_review(self) -> list[dict]:
            return self._all(
                "SELECT r.id AS run_id, r.question, r.model, r.validation, r.insufficient, r.error, "
                "f.helpful, f.reason FROM runs r LEFT JOIN feedback f ON f.run_id = r.id "
                "WHERE r.route='document' AND (r.insufficient=1 OR r.validation!='ok' "
                "OR r.error IS NOT NULL OR f.helpful=0) ORDER BY r.created_at DESC LIMIT 100")

        def save_eval(self, model: str | None, result: dict) -> str:
            eid = uuid.uuid4().hex[:10]
            self._exec("INSERT INTO eval_runs VALUES (?,?,?,?)",
                    (eid, model or "retrieval-only", now(), json.dumps(result)))
            return eid

        def list_evals(self, limit: int = 20) -> list[dict]:
            rows = self._all("SELECT * FROM eval_runs ORDER BY created_at DESC LIMIT ?", (limit,))
            for r in rows:
                r["result"] = json.loads(r["result"])
            return rows

        def stats(self) -> dict:
            d = self._one("SELECT COUNT(*) n, COALESCE(SUM(chunks),0) c FROM documents")
            r = self._one(
                "SELECT COUNT(*) n, AVG(latency_ms) l, COALESCE(SUM(retries),0) r, "
                "COALESCE(SUM(CASE WHEN error IS NOT NULL THEN 1 ELSE 0 END),0) e, "
                "COALESCE(SUM(insufficient),0) i FROM runs")
            f = self._one("SELECT COALESCE(SUM(helpful=1),0) up, COALESCE(SUM(helpful=0),0) down "
                        "FROM feedback")
            return {
                "documents": d["n"], "chunks": d["c"], "queries": r["n"],
                "avg_latency_ms": round(r["l"]) if r["l"] is not None else None,
                "retries": r["r"], "errors": r["e"], "insufficient_answers": r["i"],
                "feedback_helpful": f["up"], "feedback_not_helpful": f["down"],
            }