#!/usr/bin/env python3
"""Where did the time and the tokens go? Reads a Claude Code transcript.

Usage:
  python3 -I tiempo.py [TRANSCRIPT.jsonl] [--since ISO] [--json]

Without a path it picks the newest transcript of the current directory's
project under $CLAUDE_CONFIG_DIR (or ~/.claude)/projects/.

One row per operator prompt: when it started, how long the agent worked
until the next prompt (operator idle time is excluded), tokens, tool calls
by kind, and subagents with their reported tokens. The phase names are left
to the reader: this script only measures.
"""
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

KINDS = {
    "Agent": "subagentes", "Task": "subagentes", "Workflow": "subagentes",
    "Bash": "comandos", "Read": "lectura", "Grep": "lectura", "Glob": "lectura",
    "Edit": "escritura", "Write": "escritura", "NotebookEdit": "escritura",
    "WebSearch": "web", "WebFetch": "web", "advisor": "asesor",
}
IDLE_CAP_S = 15 * 60  # a gap this long inside a turn is treated as waiting, not work


def kind(name):
    if name in KINDS:
        return KINDS[name]
    if name.startswith("mcp__chrome-devtools"):
        return "navegador"
    if name.startswith("mcp__engram") or name.startswith("mcp__plugin_claude-mem"):
        return "memoria"
    return "otros"


WAKE_GAP_S = 120  # a notification after this much quiet woke the agent up


def new_row(t, prompt):
    return {"start": t, "last": t, "prompt": re.sub(r"\s+", " ", prompt)[:90], "work_s": 0.0,
            "out": 0, "in": 0, "cache_read": 0, "tools": Counter(), "agents": 0,
            "sub_tokens": 0, "notifications": 0}


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(x.get("text", "") for x in content if isinstance(x, dict) and x.get("type") == "text")
    return ""


def default_transcript():
    root = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
    slug = re.sub(r"[^A-Za-z0-9]", "-", str(Path.cwd()))
    files = sorted((root / slug).glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    if not files:
        sys.exit(f"no transcript found under {root / slug}")
    return files[-1]


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    since = None
    if "--since" in argv:
        since = ts(argv[argv.index("--since") + 1])
        args = [a for a in args if a != argv[argv.index("--since") + 1]]
    path = Path(args[0]) if args else default_transcript()

    turns, cur, seen_msg, asks = [], None, set(), set()
    for line in path.open(encoding="utf-8"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if "timestamp" not in d or d.get("isSidechain"):
            continue
        t = ts(d["timestamp"])
        if since and t < since:
            continue
        typ = d.get("type")
        if typ not in ("user", "assistant"):
            continue  # queue, attachment and api records are bookkeeping, not activity
        if typ == "user":
            msg = d.get("message", {})
            content = msg.get("content")
            is_result = isinstance(content, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in content)
            body = text_of(content).strip()
            if is_result or d.get("isMeta") or not body:
                pass
            elif "<task-notification>" in body:
                # A notification that wakes an idle agent starts its own row.
                if cur is None or (t - cur["last"]).total_seconds() > WAKE_GAP_S:
                    sm = re.search(r"<summary>(.*?)</summary>", body, re.S)
                    cur = new_row(t, "[aviso] " + (sm.group(1).strip() if sm else "tarea en segundo plano"))
                    turns.append(cur)
                m = re.search(r"<subagent_tokens>(\d+)</subagent_tokens>", body)
                if m:
                    cur["sub_tokens"] += int(m.group(1))
                cur["notifications"] += 1
                continue
            elif cur is not None and cur["prompt"] == re.sub(r"\s+", " ", body)[:90]:
                pass  # the same prompt logged twice (queued, then delivered)
            else:
                if body.startswith("This session is being continued"):
                    body = "[contexto compactado: la sesión sigue sola]"
                cur = new_row(t, body)
                turns.append(cur)
                continue
        if cur is None:
            continue
        gap = (t - cur["last"]).total_seconds()
        answers = typ == "user" and any(
            isinstance(x, dict) and x.get("type") == "tool_result" and x.get("tool_use_id") in asks
            for x in (d.get("message", {}).get("content") or []) if not isinstance(d.get("message", {}).get("content"), str))
        if 0 < gap < IDLE_CAP_S and not answers:
            cur["work_s"] += gap
        cur["last"] = max(cur["last"], t)
        if typ == "assistant":
            msg = d.get("message", {})
            mid = msg.get("id") or d.get("requestId")
            u = msg.get("usage") or {}
            if mid and mid not in seen_msg:
                seen_msg.add(mid)
                cur["out"] += u.get("output_tokens", 0)
                cur["in"] += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                cur["cache_read"] += u.get("cache_read_input_tokens", 0)
            for x in msg.get("content") or []:
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    if x.get("name") == "AskUserQuestion":
                        asks.add(x.get("id"))  # the wait for the operator's answer is not work
                    k = kind(x.get("name", ""))
                    cur["tools"][k] += 1
                    if k == "subagentes":
                        cur["agents"] += 1

    rows = [{
        "n": i + 1, "inicio": r["start"].astimezone().strftime("%H:%M"),
        "minutos_trabajo": round(r["work_s"] / 60, 1), "prompt": r["prompt"],
        "tokens_salida": r["out"], "tokens_entrada_nuevos": r["in"], "tokens_cache": r["cache_read"],
        "subagentes": r["agents"], "tokens_subagentes": r["sub_tokens"], "herramientas": dict(r["tools"]),
    } for i, r in enumerate(turns)]

    if "--json" in argv:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    total = sum(r["minutos_trabajo"] for r in rows)
    print(f"{path.name}: {len(rows)} pedidos, {total:.0f} min de trabajo del agente")
    for r in rows:
        tools = ", ".join(f"{k} {v}" for k, v in sorted(r["herramientas"].items(), key=lambda kv: -kv[1]))
        print(f"{r['n']:>3} {r['inicio']} {r['minutos_trabajo']:>6.1f} min  out {r['tokens_salida']:>7}  "
              f"sub {r['subagentes']}/{r['tokens_subagentes']:>7}  | {tools}\n      {r['prompt']}")


if __name__ == "__main__":
    main(sys.argv[1:])
