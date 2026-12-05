import pandas as pd
import streamlit as st
from . import common
from ..modules.semester_planner import plan_semester, project, REASONS

def render(kb):
    st.title("Semester Planner")
    s = common.student(kb)
    a, b = st.columns(2)
    term = a.selectbox("Semester", ["Fall", "Spring"])
    load = b.slider("Maximum credit hours", 9, 21, kb.rules["planning"]["load"][term], key=f"load-{term}")
    plan = plan_semester(kb, s, term, load)
    st.subheader(f"Suggested courses: {plan['credits']} credit hours")
    if plan["courses"]:
        table = pd.DataFrame([{"Course": kb.label(c["code"]), "Credit hours": c["credits"], "Why": REASONS[c["reason"]].capitalize()} for c in plan["courses"]])
        st.dataframe(table, hide_index=True, width="stretch")
        st.caption("Please check course availability and your allowed credit hours with your academic advisor.")
        with st.expander("Explain each choice"):
            for c in plan["courses"]:
                st.write("• " + c["explanation"])
        for note in plan["notes"]:
            if "your choice" in note:
                st.info(note)
        st.download_button("Download plan", table.to_csv(index=False), "semester_plan.csv", "text/csv")
    else:
        st.info("There is no course to suggest for this semester.")
    if st.checkbox("Show my plan for the following semesters"):
        out = project(kb, s, term, load)
        st.caption("This assumes you pass every suggested course.")
        for i, p in enumerate(out["semesters"], s["semester"]):
            st.markdown(f"**Semester {i}** ({p['credits']} credit hours): " + (", ".join(c["code"] for c in p["courses"]) or "no courses"))
        if out["complete"]:
            st.success("This plan covers your remaining courses.")
        else:
            st.error("Could not be planned: " + ", ".join(out["outstanding"]))
        if out["separate"]:
            st.info("Arrange with your faculty: Training.")
