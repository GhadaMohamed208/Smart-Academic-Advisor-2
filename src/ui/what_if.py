import streamlit as st
from . import common
from ..modules.what_if_simulator import simulate, SCENARIOS

def render(kb):
    st.title("What-If Simulator")
    st.write("Try a situation without changing your saved record.")
    s = common.student(kb)
    a, b, c = st.columns(3)
    scenario = a.selectbox("What if", list(SCENARIOS), format_func=SCENARIOS.get)
    code = b.selectbox("Course", sorted(kb.program_courses(s["program"]), key=lambda x: x in s["completed"]), format_func=kb.label)
    term = c.selectbox("Next semester", ["Fall", "Spring"])
    if not st.button("Show the effect", type="primary"):
        return
    try:
        r = simulate(kb, s, scenario, code, term)
    except ValueError as exc:
        st.error(str(exc))
        return
    x, y, z = st.columns(3)
    common.card(x, "Semesters left now", r["baseline_semesters"])
    common.card(y, "Semesters left in this case", r["alternative_semesters"])
    common.card(z, "Difference", f"{r['delay']:+d}")
    if r["delay"] > 0:
        st.warning(f"This could delay your study plan by {r['delay']} semester(s).")
    elif r["delay"] == 0:
        st.success("The number of semesters does not change.")
    if not r["alternative"]["complete"]:
        st.error("Some courses cannot be planned in this case.")
    st.markdown("**Courses that depend on it:** " + (", ".join(r["affected"]) or "none"))
    st.markdown("**You could no longer take:** " + (", ".join(r["newly_blocked"]) or "none"))
    st.markdown("**You could now take:** " + (", ".join(r["newly_eligible"]) or "none"))
    st.markdown(f"**Credit hours:** {r['credits_before']} → {r['credits_after']}")
    with st.expander("Compare the two study plans"):
        for col, title, data in zip(st.columns(2), ["Current plan", "This case"], [r["baseline"], r["alternative"]]):
            col.subheader(title)
            for i, p in enumerate(data["semesters"], s["semester"]):
                col.markdown(f"**Semester {i}**: " + (", ".join(c["code"] for c in p["courses"]) or "no courses"))
