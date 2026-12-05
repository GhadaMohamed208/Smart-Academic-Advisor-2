import os
import streamlit as st

def load_admin_secrets():
    for key in ("ADVISOR_ADMIN_USER", "ADVISOR_ADMIN_PASSWORD"):
        try:
            if key in st.secrets:
                os.environ.setdefault(key, str(st.secrets[key]))
        except Exception:
            pass  # no secrets file

def sign_in(role, uid):
    st.session_state.clear()
    st.session_state["user"] = {"role": role, "id": uid}

def sign_out():
    st.session_state.clear()
    st.rerun()

def current():
    return st.session_state.get("user")
