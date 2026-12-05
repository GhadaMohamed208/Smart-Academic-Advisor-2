import streamlit as st
from . import session
from ..services.auth import AuthError, demo_login, admin_login

def render():
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        st.title("🎓 MUST Academic Advising System")
        st.write("Plan your courses and follow your progress in AI, CS and IS.")
        with st.form("student-login"):
            st.subheader("Demo sign in")
            email = st.text_input("Email", placeholder="name@example.com")
            password = st.text_input("Demo password (type anything)", type="password")
            if st.form_submit_button("Sign in", type="primary", width="stretch"):
                try:
                    session.sign_in("student", demo_login(email, password))
                    st.rerun()
                except AuthError as exc:
                    st.error(str(exc))
        with st.expander("Administrator"):
            session.load_admin_secrets()
            with st.form("admin-login"):
                name = st.text_input("Administrator username")
                secret = st.text_input("Administrator password", type="password")
                if st.form_submit_button("Administrator sign in"):
                    try:
                        session.sign_in("admin", admin_login(name, secret))
                        st.rerun()
                    except AuthError as exc:
                        st.error(str(exc))
