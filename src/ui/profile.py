import streamlit as st
from . import common, session
from ..database.models import Student
from ..services.auth import ensure_profile

def render(kb):
    uid = common.require("student")["id"]
    st.title("Student Profile")
    store = common.db()
    flash = st.session_state.pop("flash", None)
    if flash:
        st.success(flash)
    current = ensure_profile(uid)
    version = st.session_state.get("profile_version", 0)
    ids = list(kb.programs)
    program = st.selectbox("Program", ids, index=ids.index(current["program"]) if current["program"] in ids else 0,
                           format_func=lambda p: kb.programs[p]["name"], key=f"program-{version}")
    courses = kb.program_courses(program)
    with st.form(f"profile-{program}-{version}"):
        name = st.text_input("Name", value=current["name"])
        a, b = st.columns(2)
        semester = a.number_input("Current semester", 1, 20, current["semester"])
        gpa_text = b.text_input("GPA (optional)", value="" if current["gpa"] is None else str(current["gpa"]))
        done = st.multiselect("Courses you passed", courses, default=[c for c in current["completed"] if c in courses], format_func=kb.label)
        failed = st.multiselect("Courses you failed and have not passed yet", courses, default=[c for c in current["failed"] if c in courses], format_func=kb.label)
        with st.expander("Notes (optional)"):
            notes = st.text_area("Your preferences or notes", value=current["preferences"])
        submitted = st.form_submit_button("Save", type="primary")
    if submitted:
        try:
            try:
                gpa = float(gpa_text) if gpa_text.strip() else None
            except ValueError:
                raise ValueError("GPA must be a number between 0 and 4.")
            if gpa is not None and not 0 <= gpa <= 4:
                raise ValueError("GPA must be a number between 0 and 4.")
            if not name.strip():
                raise ValueError("Please enter your name.")
            if set(done) & set(failed):
                raise ValueError("A course cannot be both passed and failed: " + ", ".join(sorted(set(done) & set(failed))))
            store.save(Student(uid, name.strip(), program, int(semester), done, failed, gpa, notes).to_dict())
            st.session_state["flash"] = "Profile saved."
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    st.metric("Credit hours passed", kb.credits(current["completed"]))
    with st.expander("Reset or delete my profile"):
        sure = st.checkbox("I understand this cannot be undone")
        a, b = st.columns(2)
        if a.button("Clear my academic record", disabled=not sure):
            store.reset(uid)
            st.session_state["profile_version"] = version + 1
            st.session_state["flash"] = "Your record was cleared."
            st.rerun()
        if b.button("Delete my profile and sign out", disabled=not sure):
            store.delete(uid)
            session.sign_out()
