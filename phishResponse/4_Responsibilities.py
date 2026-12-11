import streamlit as st
from datetime import datetime

import style


ROLES = [
    "Incident Lead / Manager",
    "IT Support",
    "Data Protection Lead",
    "Staff Reporter",
]

ROLE_DESCRIPTIONS = {
    "Incident Lead / Manager": (
        "Coordinates the response and decides when to escalate."
    ),
    "IT Support": (
        "Checks affected accounts or devices and carries out technical actions."
    ),
    "Data Protection Lead": (
        "Reviews whether personal data may be involved and advises on reporting."
    ),
    "Staff Reporter": (
        "Provides details and preserves the suspicious message or email."
    ),
}


def _clear_assignment(incident_id):
    st.session_state.assignments.pop(incident_id, None)
    st.session_state[f"responsibility_role_{incident_id}"] = ROLES[0]
    st.session_state[f"responsibility_person_{incident_id}"] = ""
    st.session_state[f"responsibility_follow_up_{incident_id}"] = ""


def render_responsibilities_page():
    st.session_state.setdefault("incidents", [])
    st.session_state.setdefault("assessments", {})
    st.session_state.setdefault("assignments", {})

    incidents = st.session_state.incidents
    assignments = st.session_state.assignments
    st.header("Incident responsibilities", icon=":material/groups:")
    st.caption(
        "Assign an owner and record the next follow-up action for each incident."
    )

    if not incidents:
        st.info("Report an incident first, then assign response responsibilities.")
        return

    incidents_by_id = {}
    choices = []
    for index, incident in enumerate(incidents):
        incident_id = (
            incident.get("Incident ID")
            or incident.get("id")
            or f"PH-{index + 1}"
        )
        title = (
            incident.get("Title")
            or incident.get("title")
            or incident.get("Description")
            or incident.get("description")
            or "Untitled incident"
        )
        incident.setdefault("Incident ID", incident_id)
        incident.setdefault("Title", title)
        incidents_by_id[incident_id] = incident
        choices.append(f"{incident_id} - {title}")

    selected_choice = st.selectbox(
        "Choose an incident",
        choices,
        key="responsibility_incident",
    )
    incident_id = selected_choice.split(" - ", 1)[0]
    incident = incidents_by_id[incident_id]
    assessment = st.session_state.assessments.get(incident_id, {})
    assignment = assignments.get(incident_id, {})

    st.subheader(incident["Title"], icon=":material/mail:")
    st.write(incident.get("Description") or "No description was provided.")
    if assessment:
        priority = assessment.get("priority", "Not set")
        st.markdown(
            f"**Suggested priority:** {style.priority_icon(priority)} {priority}"
        )
    else:
        st.caption("This incident has not been assessed yet.")

    role_default = assignment.get("role", ROLES[0])
    role_index = ROLES.index(role_default) if role_default in ROLES else 0

    with st.form(f"responsibility_form_{incident_id}", border=True):
        st.subheader("Assign response owner", icon=":material/person_add:")
        responsible_role = st.selectbox(
            "Responsible role",
            ROLES,
            index=role_index,
            key=f"responsibility_role_{incident_id}",
        )
        responsible_person = st.text_input(
            "Person assigned",
            value=assignment.get("person", ""),
            placeholder="For example, the on-call IT contact",
            key=f"responsibility_person_{incident_id}",
        )
        st.divider()
        follow_up = st.text_area(
            "Follow-up action",
            value=assignment.get("follow_up", ""),
            placeholder="Describe the next action this person should take.",
            key=f"responsibility_follow_up_{incident_id}",
        )
        submitted = st.form_submit_button(
            "Save responsibility",
            icon=":material/save:",
            type="primary",
        )

    if submitted:
        assignment = {
            "role": responsible_role,
            "person": responsible_person.strip(),
            "follow_up": follow_up.strip(),
            "updated_at": datetime.now().isoformat(timespec="minutes"),
        }
        assignments[incident_id] = assignment
        with st.container(key="responsibility-success-feedback"):
            st.success("Responsibility saved for this session.")

    assignment = assignments.get(incident_id)
    if assignment:
        st.subheader("Current assignment", icon=":material/assignment_ind:")
        with st.container(border=True):
            st.write(f"**Role:** {assignment['role']}")
            st.write(
                f"**Assigned to:** {assignment.get('person') or 'Not specified'}"
            )
            st.write(
                f"**Next action:** {assignment.get('follow_up') or 'Not specified'}"
            )
            if assignment.get("updated_at"):
                st.caption(f"Updated {assignment['updated_at']}")

        st.button(
            "Clear assignment",
            icon=":material/delete:",
            on_click=_clear_assignment,
            args=(incident_id,),
        )

    with st.expander("Role guidance", icon=":material/info:"):
        for role, description in ROLE_DESCRIPTIONS.items():
            st.markdown(f"**{role}:** {description}")

    st.caption(
        "Assignments are stored in this Streamlit session. This prototype "
        "does not notify the assigned person."
    )


if __name__ == "__main__":
    st.set_page_config(
        page_title="Responsibilities",
        page_icon=":material/groups:",
        layout="wide",
    )
    render_responsibilities_page()
