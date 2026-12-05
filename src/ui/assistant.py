import streamlit as st
from . import common
from ..modules.academic_assistant import answer

EXAMPLES = ["What are the graduation requirements for AI?", "What are the prerequisites for AI.414?",
            "How many credit hours do I have remaining?", "What courses can I register for next semester?",
            "What is the difference between AI, CS, and IS?", "Why am I not eligible for AI.466?"]

def render(kb):
    st.title("Academic Assistant")
    st.write("Ask about courses, prerequisites or your progress.")
    s = common.student(kb)
    picked = st.selectbox("Example questions", ["Choose an example"] + EXAMPLES)
    ask_example = st.button("Ask", disabled=picked == "Choose an example")
    typed = st.chat_input("Type your question")
    question = typed or (picked if ask_example else None)
    history = st.session_state.setdefault("chat", [])
    if question:
        history.append((question, answer(kb, question, s, "Fall")))
    for q, r in history:
        with st.chat_message("user"):
            st.text(q)
        with st.chat_message("assistant"):
            if r["found"]:
                st.markdown(r["answer"].replace("\n", "  \n"))
            else:
                st.warning(r["answer"])
    if history and st.button("Clear"):
        history.clear()
        st.rerun()
