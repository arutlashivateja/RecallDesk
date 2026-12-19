"""RecallDesk agent — Groq LLM + Hindsight Cloud memory (retain / recall / reflect)."""

import os
import asyncio
import concurrent.futures
from dotenv import load_dotenv
from groq import Groq
from hindsight_client import Hindsight

import asyncio


def _hs_call(async_op):
    """Run one async Hindsight operation on a fresh thread + fresh event loop.
    Fixes: 'Event loop is closed' on Streamlit Cloud / Python 3.14."""

    def _runner():
        async def _main():
            client = Hindsight(
                base_url=HINDSIGHT_BASE_URL, api_key=HINDSIGHT_API_KEY
            )
            try:
                return await async_op(client)
            finally:
                try:
                    await client.aclose()
                except Exception:
                    pass

        return asyncio.run(_main())

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(_runner).result()


def recall_context(user_message: str) -> str:
    """Pull relevant memories for this message from Hindsight."""

    async def op(client):
        return await client.arecall(
            bank_id=BANK_ID, query=user_message, budget="mid"
        )

    try:
        results = _hs_call(op)
        return "\n".join(f"- {r.text}" for r in results.results)
    except Exception:
        return ""


def retain_memory(user_message: str, agent_reply: str) -> None:
    """Store what happened in this turn so future turns can recall it."""

    async def op(client):
        await client.aretain(
            bank_id=BANK_ID,
            content=(
                f"Customer said: {user_message}\n"
                f"Agent replied: {agent_reply}"
            ),
            context="live support conversation",
        )

    try:
        _hs_call(op)
    except Exception:
        pass  # never crash the chat on a memory write


def list_stored_memories(limit: int = 30) -> list[str]:
    """List facts currently stored in the memory bank (for the Memory Inspector)."""

    async def op(client):
        return await client.alist_memories(bank_id=BANK_ID, limit=limit)

    try:
        result = _hs_call(op)
    except Exception as exc:
        return [f"(could not load memories: {exc})"]

    raw = result
    for attr in ("memories", "items", "results", "data"):
        if hasattr(raw, attr):
            raw = getattr(raw, attr)
            break
    if isinstance(raw, dict):
        for key in ("memories", "items", "results", "data"):
            if key in raw:
                raw = raw[key]
                break
    if not isinstance(raw, list):
        return [f"(unexpected response type: {type(result).__name__})"]

    lines: list[str] = []
    for memory in raw:
        if isinstance(memory, str):
            text = memory
        elif isinstance(memory, dict):
            text = str(memory.get("text") or memory.get("content") or memory)
        else:
            text = str(
                getattr(memory, "text", None)
                or getattr(memory, "content", None)
                or memory
            )
        lines.append(text)
    return lines