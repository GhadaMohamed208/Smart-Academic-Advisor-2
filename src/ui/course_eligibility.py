import streamlit as st
from . import common
from ..modules.course_eligibility import Evaluation
from ..core.explanation_engine import proof_text

def render(kb):
    st.title("Course Eligibility")
    s = common.student(kb)
    ev = Evaluation(kb, s)
    code = st.selectbox("Choose a course", sorted(kb.program_courses(s["program"]), key=lambda x: x in s["completed"]), format_func=kb.label)
    r = ev.check(code)
    if r["allowed"]:
        st.success(f"**You can take {kb.label(code)}.**")
    elif code in s["completed"]:
        st.info(f"**You already passed {kb.label(code)}.**")
    else:
        st.error(f"**You cannot take {kb.label(code)} yet.**")
    for reason in r["reasons"]:
        st.write("• " + reason)
    a, b = st.columns(2)
    a.markdown("**Missing prerequisites**\n\n" + (", ".join(r["missing_prerequisites"]) or "None"))
    b.markdown("**Courses it leads to**\n\n" + (", ".join(r["unlocks"]) or "None"))
    with st.expander("How was this decided?"):
        if r["steps"]:
            st.markdown("##### Step by step (forward chaining)")
            common.steps(r["steps"])
        st.markdown("##### Proof from the goal (backward chaining)")
        proof = ev.proof(code)
        if proof:
            st.code(proof_text(proof), language=None)
        else:
            st.write(f"The goal `eligible({code})` cannot be proven from your record.")
    with st.expander("All courses you can take now"):
        st.write(", ".join(ev.eligible) or "None")
