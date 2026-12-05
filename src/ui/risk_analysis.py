import streamlit as st
from . import common
from ..modules.risk_detection import analyse

def render(kb):
    st.title("Academic Risk")
    s = common.student(kb)
    term = st.selectbox("Semester", ["Fall", "Spring"])
    with st.expander("Check the courses I plan to register (optional)"):
        chosen = st.multiselect("Courses", [c for c in kb.program_courses(s["program"]) if c not in s["completed"]], format_func=kb.label)
        st.caption(f"Selected: {kb.credits(chosen)} credit hours")
    risks = analyse(kb, s, term, chosen or None)
    cols = st.columns(3)
    for col, level in zip(cols, ["High", "Medium", "Low"]):
        common.card(col, f"{level} alerts", sum(r["level"] == level for r in risks))
    if not risks:
        st.success("No academic risks found.")
    for r in risks:
        with st.container(border=True):
            st.markdown(f"{ {'High': '🔴', 'Medium': '🟠', 'Low': '🔵'}[r['level']]} **{r['issue']}**")
            st.write(r["explanation"])
            st.markdown(f"**What to do:** {r['action']}")
