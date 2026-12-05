import plotly.graph_objects as go
import streamlit as st
from . import common
from ..modules.graduation_tracker import progress

def render(kb):
    st.title("Graduation Progress")
    s = common.student(kb)
    g = progress(kb, s)
    known = g["total"] is not None
    cols = st.columns(4)
    values = [("Required credit hours", g["total"] if known else "To be confirmed"), ("Completed", g["counted"]),
              ("Remaining", g["remaining"] if known else "To be confirmed"),
              ("Completion", f"{g['percent']}%") if known else ("Courses done", f"{g['items_done']} / {g['items_total']}")]
    for col, (k, v) in zip(cols, values):
        common.card(col, k, v)
    left, right = st.columns([1, 2])
    done, rest = (g["counted"], g["remaining"]) if known else (g["items_done"], g["items_total"] - g["items_done"])
    pie = go.Figure(go.Pie(labels=["Completed", "Remaining"], values=[done, rest], hole=.65, marker_colors=["#1d4ed8", "#dbe3f3"], sort=False))
    pie.update_layout(height=320, margin=dict(t=30, b=10), title_text="Credit hours" if known else "Courses")
    left.plotly_chart(pie, width="stretch")
    names = [{"core": "Core", "training": "Training"}.get(c["id"], c["id"]) for c in g["categories"]]
    bar = go.Figure([go.Bar(name="Completed", x=names, y=[c["items_done"] for c in g["categories"]], marker_color="#1d4ed8"),
                     go.Bar(name="Outstanding", x=names, y=[c["items_required"] - c["items_done"] for c in g["categories"]], marker_color="#cbd5e1")])
    bar.update_layout(barmode="stack", height=320, margin=dict(t=30, b=10), yaxis_title="Courses")
    right.plotly_chart(bar, width="stretch")
    if g["blockers"]:
        st.warning("Still to do:\n\n- " + "\n- ".join(g["blockers"]))
    else:
        st.success("You have completed all the courses in your study plan.")
    if g["to_confirm"]:
        st.caption("Graduation cannot be confirmed yet. " + ". ".join(g["to_confirm"]) + ".")
    elif g["ready"]:
        st.success("All recorded graduation requirements are met.")
    st.subheader("Details")
    for c in g["categories"]:
        with st.expander(f"{c['name']}: {c['items_done']} of {c['items_required']} done"):
            st.markdown("**Completed:** " + (", ".join(c["completed"]) or "none"))
            label = "You can choose from" if c["type"] == "elective" else "Remaining"
            st.markdown(f"**{label}:** " + (", ".join(c["remaining"]) or "none"))
