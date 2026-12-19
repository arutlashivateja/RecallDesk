"""RecallDesk agent — Groq LLM + Hindsight Cloud memory (retain / recall / reflect)."""

import os
import asyncio
import concurrent.futures

from dotenv import load_dotenv
from groq import Groq
from hindsight_client import Hindsight

load_dotenv()


def _config(name: str, default: str = "") -> str:
    """Read config from .env (local) or Streamlit secrets (cloud)."""
    value = os.getenv(name)
    if value:
        return value.strip().strip('"').strip("'")
    try:
        import streamlit as st
        return str(st.secrets[name]).strip().strip('"').strip("'")
    except Exception:
        return default


# --- Config from .env (local) or Streamlit secrets (cloud) ---
GROQ_API_KEY = _config("GROQ_API_KEY")
HINDSIGHT_API_KEY = _config("HINDSIGHT_API_KEY")
HINDSIGHT_BASE_URL = _config("HINDSIGHT_BASE_URL", "https://api.hindsight.ai")
GROQ_MODEL = _config("GROQ_MODEL", "openai/gpt-oss-120b")
BANK_ID = _config("BANK_ID", "recalldesk-demo")

# --- Clients ---
groq = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = (
    "You are RecallDesk, a senior customer support agent for a SaaS company. "
    "You handle billing, payments, and account issues. "
    "Be concise, professional, and warm. "
    "If you have memories about the customer, use them naturally — "
    "mention names, plans, past tickets, and preferences when relevant. "
    "If you have no memories, answer generically without inventing details."
)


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


def ensure_bank() -> None:
    """Create the memory bank if it doesn't exist yet."""

    async def op(client):
        await client.create_bank(
            bank_id=BANK_ID,
            name="RecallDesk Demo",
            mission=(
                "Remember every SaaS customer: identity, company, plan, "
                "past issues, fixes tried, and communication preferences."
            ),
        )

    try:
        _hs_call(op)
    except Exception:
        pass  # bank already exists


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


def answer(user_message: str, memory_enabled: bool) -> tuple[str, str]:
    """
    Generate a reply.
    memory_enabled=False → pure generic agent (the BEFORE demo)
    memory_enabled=True  → recall before + retain after (the AFTER demo)
    Returns (reply, memory_context_used).
    """
    context = ""
    if memory_enabled:
        context = recall_context(user_message)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if context:
        messages.append(
            {
                "role": "system",
                "content": (
                    "Known memories about this customer:\n"
                    f"{context}\n"
                    "Use them naturally if they are relevant."
                ),
            }
        )
    messages.append({"role": "user", "content": user_message})

    response = groq.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.4,
    )
    reply = response.choices[0].message.content or ""

    if memory_enabled:
        retain_memory(user_message, reply)

    return reply, context