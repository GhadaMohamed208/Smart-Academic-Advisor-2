import streamlit as st
from . import common
from ..modules.graduation_tracker import progress
from ..modules.risk_detection import analyse
from ..modules.semester_planner import plan_semester

def render(kb):
    st.title("🎓 MUST Academic Advising System")
    s = common.student(kb)
    g = progress(kb, s)
    st.subheader(f"Welcome, {s['name']}")
    st.caption(f"{kb.programs[s['program']]['name']} · Semester {s['semester']}")
    if not s["completed"]:
        st.info("Start in **Student Profile**: choose your program and add the courses you have passed.")
    a, b, c = st.columns(3)
    common.card(a, "Completed credit hours", g["counted"])
    common.card(b, "Remaining credit hours", g["remaining"] if g["total"] else "To be confirmed")
    common.card(c, "Progress", f"{g['percent']}%" if g["total"] else f"{g['items_done']} of {g['items_total']} courses")
    st.progress(min((g["percent"] if g["total"] else g["items_percent"]) / 100, 1.0))
    left, right = st.columns(2)
    with left:
        st.subheader("Suggested next courses")
        plan = plan_semester(kb, s, "Fall")
        for course in plan["courses"]:
            with st.expander(f"{kb.label(course['code'])} · {course['credits']} credit hours"):
                st.write(course["explanation"])
        if not plan["courses"]:
            st.write("No courses to suggest right now.")
    with right:
        st.subheader("Academic alerts")
        alerts = [r for r in analyse(kb, s, "Fall") if r["level"] != "Low"]
        if not alerts:
            st.success("No important alerts.")
        for r in alerts[:4]:
            {"High": st.error, "Medium": st.warning}[r["level"]](f"**{r['issue']}**\n\n{r['action']}")
