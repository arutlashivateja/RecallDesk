"""RecallDesk — Streamlit chat UI with a Hindsight memory toggle."""

import streamlit as st

import agent

# --- Page setup ---
st.set_page_config(page_title="RecallDesk", page_icon="🧠", layout="centered")

# --- Remember state between messages ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "memory_on" not in st.session_state:
    st.session_state.memory_on = False
if "inspector" not in st.session_state:
    st.session_state.inspector = None

# --- Sidebar: memory toggle + controls ---
with st.sidebar:
    st.title("🧠 RecallDesk")
    st.caption("SaaS support agent with long-term memory")

    memory_on = st.toggle(
        "Hindsight Memory",
        value=st.session_state.memory_on,
        help="OFF = generic stateless agent. ON = recall before answering, retain after.",
    )
    st.session_state.memory_on = memory_on

    if memory_on:
        st.success("Memory **ON** — recall → answer → retain")
    else:
        st.error("Memory **OFF** — generic replies, nothing saved")

        st.divider()
    if st.button("🔄 Reset conversation"):
        st.session_state.messages = []
        st.rerun()

    # --- Memory Inspector: see what Hindsight has stored ---
    st.divider()
    st.markdown("**🧠 Memory Inspector**")
    if st.button("Load stored memories"):
        with st.spinner("Reading Hindsight bank…"):
            st.session_state.inspector = agent.list_stored_memories()

    if st.session_state.inspector is not None:
        st.caption(
            f"{len(st.session_state.inspector)} memories in bank `{agent.BANK_ID}`"
        )
        for i, text in enumerate(st.session_state.inspector, start=1):
            st.markdown(f"**{i}.** {text}")

        st.caption(f"LLM: `{agent.GROQ_MODEL}`")
    st.caption(f"Memory bank: `{agent.BANK_ID}`")
    st.divider()
    g = agent.GROQ_API_KEY
    h = agent.HINDSIGHT_API_KEY
    st.caption(f"Groq key: {'✅ loaded (' + str(len(g)) + ' chars)' if g else '❌ MISSING'}")
    st.caption(f"Hindsight key: {'✅ loaded (' + str(len(h)) + ' chars)' if h else '❌ MISSING'}")

# --- Header shows current mode (good for the video) ---
mode_badge = "🟢 Memory ON" if st.session_state.memory_on else "🔴 Memory OFF"
st.header("RecallDesk")
st.caption(f"AI customer support agent · {mode_badge}")

if not st.session_state.messages:
    st.info(
        "**Demo script:**\n"
        "1. Keep memory **OFF** → send *“Payment failed for my company”* "
        "→ then *“Same issue again”* (both replies are generic).\n"
        "2. Toggle memory **ON** → send *“Same issue again”* "
        "→ the agent recalls the customer and past issue."
    )

# --- Show chat history ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("context"):
            with st.expander("🧠 Hindsight recalled memories"):
                st.code(msg["context"], language=None)

# --- New message box ---
if prompt := st.chat_input("Message the support agent…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            reply, context = agent.answer(prompt, st.session_state.memory_on)
        st.markdown(reply)

        if context:
            with st.expander("🧠 Hindsight recalled memories"):
                st.code(context, language=None)
        elif st.session_state.memory_on:
            st.caption("No prior memories yet for this message — first turn is stored now.")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": reply,
            "context": context if st.session_state.memory_on else "",
        }
    )