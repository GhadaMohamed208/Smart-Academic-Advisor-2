import re
import pandas as pd
import streamlit as st
from . import common

def render(kb):
    st.title("Course Catalog")
    user = st.session_state.get("user", {})
    mine = common.db().get(user.get("id", "")) if user.get("role") == "student" else None
    ids = list(kb.programs)
    a, b, c = st.columns([1.2, 1.2, 1.6])
    program = a.selectbox("Program", ids, index=ids.index(mine["program"]) if mine and mine["program"] in ids else 0,
                          format_func=lambda p: kb.programs[p]["name"])
    cats = [cat["name"] for cat in kb.categories(program)]
    category = b.selectbox("Course type", ["All"] + cats)
    text = re.sub(r"[ .\-]", "", c.text_input("Search by code or name").lower())
    rows, starred = [], False
    for code in kb.program_courses(program):
        course, cat = kb.courses[code], kb.category_of(program, code)
        if category not in ("All", cat["name"]) or (text and text not in re.sub(r"[ .\-]", "", f"{code}{course['name']}".lower())):
            continue
        hours = "To be confirmed" if course["credits"] is None else str(course["credits"])
        if course.get("credits_status") == "provisional":
            hours, starred = hours + " *", True
        need = list(kb.requires(code, program)) + ([f"{kb.min_credits(code, program)} credit hours"] if kb.min_credits(code, program) else [])
        sem = str(kb.chart_semester(program, code)) if cat["type"] == "mandatory" else "Elective"
        row = {"Code": code, "Name": course["name"], "Credit hours": hours, "Prerequisites": ", ".join(need) or "None",
               "Semester": sem, "Type": cat["name"]}
        rows.append(row)
    if not rows:
        st.info("No course matches your search.")
        return
    table = pd.DataFrame(rows)
    if not table["Name"].any():
        table = table.drop(columns="Name")
    st.caption(f"{len(rows)} courses")
    st.dataframe(table, hide_index=True, width="stretch", height=480)
    if starred:
        st.caption("\\* One elective is worth 2 credit hours; it is not yet identified.")
