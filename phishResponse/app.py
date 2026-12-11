import runpy
from pathlib import Path
from datetime import datetime

import streamlit as st
import style


st.set_page_config(
    page_title="PhishResponse",
    page_icon=":material/shield:",
    layout="wide",
)

style.load_css()
style.show_logo()

st.session_state.setdefault("incidents", [])
st.session_state.setdefault("checklists", {})
st.session_state.setdefault("assignments", {})

dark_mode = st.sidebar.toggle(
    "Dark mode",
    key="dark_mode",
    help="Switch between light and dark appearance.",
)
style.set_theme(dark_mode)


def load_page_renderer(filename, function_name):
    module_path = Path(__file__).with_name(filename)
    namespace = runpy.run_path(str(module_path))
    renderer = namespace.get(function_name)
    if not callable(renderer):
        raise RuntimeError(
            f"{filename} must define a callable {function_name}()"
        )
    return renderer


render_report_page = load_page_renderer(
    "1_Report_Incident.py",
    "render_report_page",
)
render_assessment_page = load_page_renderer(
    "2_Assess_Incident.py",
    "render_assessment_page",
)
render_checklist_page = load_page_renderer(
    "3_Response_Checklist.py",
    "render_checklist_page",
)
render_responsibilities_page = load_page_renderer(
    "4_Responsibilities.py",
    "render_responsibilities_page",
)
render_incident_reports_page = load_page_renderer(
    "5_Incident_Reports.py",
    "render_incident_reports_page",
)


def get_incident(incident_id):
    return next(
        (
            incident
            for incident in st.session_state.incidents
            if incident.get("Incident ID") == incident_id
        ),
        None,
    )


def incident_options():
    options = []
    for index, incident in enumerate(st.session_state.incidents):
        incident_id = incident.get("Incident ID", f"PH-{index + 1}")
        title = incident.get("Title", incident.get("description", "Untitled incident"))
        options.append(f"{incident_id} - {title}")
    return options


def incident_id_from_selection(selection):
    return selection.split(" - ", 1)[0]


navigation_pages = [
    "Dashboard",
    "Report an incident",
    "Assess an incident",
    "Response checklist",
    "Responsibilities",
    "Incident reports",
]
navigation_icons = {
    "Dashboard": "dashboard",
    "Report an incident": "mail",
    "Assess an incident": "analytics",
    "Response checklist": "checklist",
    "Responsibilities": "groups",
    "Incident reports": "description",
}
st.sidebar.subheader("Navigation", icon=":material/menu:")
st.sidebar.divider()
page = st.sidebar.radio(
    "Pages",
    navigation_pages,
    format_func=lambda item: (
        f":material/{navigation_icons[item]}: {item}"
    ),
    key="main_navigation",
    label_visibility="collapsed",
)

if page == "Dashboard":
    with st.container(key="dashboard-hero"):
        style.show_dashboard_hero_logo()
else:
    st.title("PhishResponse", icon=":material/shield:")
    st.caption("Phishing incident response support system")
style.show_decorative_divider()

incidents = st.session_state.incidents

if page == "Dashboard":
    st.header("Incident overview", icon=":material/dashboard:")
    st.caption(
        "Report suspicious emails, assess exposure, and coordinate response "
        "actions from one place."
    )

    if not incidents:
        st.info("No incidents have been reported yet.")

    reported = len(incidents)
    under_assessment = sum(
        incident["Status"] == "Under Assessment" for incident in incidents
    )
    resolved = sum(
        incident["Status"] == "Resolved" for incident in incidents
    )

    col1, col2, col3 = st.columns(3, gap="large")
    dashboard_cards = [
        (col1, "dashboard-card-reported", "mail", "Reported incidents", reported),
        (
            col2,
            "dashboard-card-assessment",
            "manage_search",
            "Under assessment",
            under_assessment,
        ),
        (
            col3,
            "dashboard-card-resolved",
            "check_circle",
            "Resolved incidents",
            resolved,
        ),
    ]
    for column, key, icon, label, value in dashboard_cards:
        with column.container(key=key, border=True):
            st.markdown(f":material/{icon}:")
            st.metric(label, value, border=False)

    st.subheader("Response workflow", icon=":material/route:")
    workflow_steps = [
        ("mail", "Report", "Record the suspicious email and what happened."),
        ("analytics", "Assess", "Review exposure and assign a priority."),
        ("checklist", "Respond", "Complete the incident-specific checklist."),
        ("groups", "Coordinate", "Confirm responsibilities with the response team."),
        ("check_circle", "Resolve", "Close the incident and download its report."),
    ]
    with st.grid(3, gap="medium"):
        for number, (icon, title, description) in enumerate(workflow_steps, start=1):
            with st.container(
                border=True,
                key=f"workflow-step-{number}",
            ):
                st.caption(f"STEP {number}")
                st.markdown(f":material/{icon}:")
                st.markdown(f"**{title}**")
                st.caption(description)

elif page == "Report an incident":
    render_report_page()

elif page == "Assess an incident":
    render_assessment_page()

elif page == "Response checklist":
    render_checklist_page()

elif page == "Responsibilities":
    render_responsibilities_page()

elif page == "Incident reports":
    render_incident_reports_page()

style.show_decorative_divider(footer=True)
st.caption("PhishResponse · Incident response support")