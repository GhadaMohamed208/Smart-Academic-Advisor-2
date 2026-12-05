import streamlit as st
from ..services import prolog_bridge
from ..modules.semester_planner import plan_semester
from ..modules.course_eligibility import Evaluation
from ..core.rule_engine import RULES
from . import common
from ..services.data_loader import load_sample_students

def render(kb):
    st.title("About")
    st.write("**MUST Academic Advising System** helps AI, CS and IS students choose courses and follow their progress. "
             "Its answers come from rules based on the curriculum charts. Please confirm important decisions with your academic advisor.")
    with st.expander("Information still to be confirmed by the faculty"):
        for item in kb.rules.get("needs_confirmation", []):
            st.write("• " + item)
    with st.expander("How the expert system works"):
        st.write("Knowledge base → student facts → inference engine (forward and backward chaining) → explanation. "
                 "A SWI-Prolog version uses the same knowledge base.")
        st.write(f"{len(kb.courses) - 1} course codes plus Training · {len(kb.programs)} programs · {len(RULES)} Python rules")
        st.table([{"Rule": r.name, "Meaning": r.description} for r in RULES])
    st.subheader("Compare Python and Prolog")
    if not prolog_bridge.available():
        st.info("Prolog is not available on this computer, so this comparison is turned off. Everything else works.")
        return
    if st.session_state["user"]["role"] == "admin":
        samples = {s["name"]: s for s in load_sample_students()}
        s = samples[st.selectbox("Test record", list(samples))]
    else:
        s = common.student(kb)
    term = st.selectbox("Term", ["Fall", "Spring"])
    if st.button("Run both engines"):
        try:
            pl = prolog_bridge.evaluate(s, term)
        except Exception as exc:
            st.error(str(exc))
            return
        py_e = Evaluation(kb, s).eligible
        py_p = sorted(c["code"] for c in plan_semester(kb, s, term)["courses"])
        st.table([{"Result": "Eligible courses", "Prolog": ", ".join(pl["eligible"]), "Python": ", ".join(py_e), "Match": "✅" if pl["eligible"] == py_e else "❌"},
                  {"Result": "Semester plan", "Prolog": ", ".join(pl["plan"]), "Python": ", ".join(py_p), "Match": "✅" if pl["plan"] == py_p else "❌"}])
