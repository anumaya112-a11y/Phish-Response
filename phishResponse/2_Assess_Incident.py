import streamlit as st
from datetime import datetime

import style


ANSWER_OPTIONS = ["Yes", "No", "Not sure"]


def _answer_index(saved_assessment, answer_key):
    answer = saved_assessment.get(answer_key, "No") if saved_assessment else "No"
    return ANSWER_OPTIONS.index(answer) if answer in ANSWER_OPTIONS else 1


def _reset_assessment(incident, incident_id):
    st.session_state.assessments.pop(incident_id, None)
    incident["Status"] = "Reported"
    incident["Risk Level"] = "Not assessed"
    incident["Assessment Notes"] = ""
    for key in ("clicked_link", "shared_information", "signs_of_compromise"):
        st.session_state[f"assessment_{key}_{incident_id}"] = "No"


def _open_checklist():
    st.session_state["main_navigation"] = "Response checklist"


def _mark_resolved(incident):
    incident["Status"] = "Resolved"
    incident["Resolved At"] = datetime.now().isoformat(timespec="minutes")


def render_assessment_page():
    st.session_state.setdefault("incidents", [])
    st.session_state.setdefault("assessments", {})

    incidents = st.session_state.incidents
    st.header("Guided assessment", icon=":material/analytics:")
    st.write(
        "Answer the questions and save an assessment to update the incident "
        "priority and response status."
    )

    if not incidents:
        st.info("There are no incidents to assess. Submit a report first.")
        return

    incident_choices = []
    incidents_by_id = {}
    for index, incident in enumerate(incidents):
        incident_id = (
            incident.get("Incident ID")
            or incident.get("id")
            or f"PH-{index + 1}"
        )
        incident.setdefault("Incident ID", incident_id)
        incident.setdefault(
            "Title",
            incident.get("title")
            or incident.get("description")
            or "Untitled incident",
        )
        incident.setdefault("Description", incident.get("description", ""))
        incident.setdefault("Status", "Reported")
        incidents_by_id[incident_id] = incident
        incident_choices.append(f"{incident_id} - {incident['Title']}")

    selected_choice = st.selectbox(
        "Choose an incident",
        incident_choices,
        key="assessment_incident",
    )
    incident_id = selected_choice.split(" - ", 1)[0]
    incident = incidents_by_id[incident_id]

    st.subheader(incident["Title"], icon=":material/mail:")
    st.write(incident.get("Description") or "No description was provided.")
    st.table(
        {
            "Incident ID": incident_id,
            "Reported by": incident.get("Reported By", "Not recorded"),
            "Sender": incident.get("Sender Email", "Not recorded"),
            "Current status": incident["Status"],
            "Current risk level": incident.get("Risk Level", "Not assessed"),
        }
    )

    saved_assessment = st.session_state.assessments.get(incident_id)
    with st.form("assessment_form", border=True):
        st.subheader("Exposure review", icon=":material/link:")
        clicked_link = st.radio(
            "Did anyone click a link or open an attachment?",
            ANSWER_OPTIONS,
            index=_answer_index(saved_assessment, "clicked_link"),
            horizontal=True,
            key=f"assessment_clicked_link_{incident_id}",
        )
        shared_information = st.radio(
            "Was a password or sensitive information entered or shared?",
            ANSWER_OPTIONS,
            index=_answer_index(saved_assessment, "shared_information"),
            horizontal=True,
            key=f"assessment_shared_information_{incident_id}",
        )
        st.divider()
        st.subheader("Account and device impact", icon=":material/devices:")
        signs_of_compromise = st.radio(
            "Are there signs that an account or device may be compromised?",
            ANSWER_OPTIONS,
            index=_answer_index(saved_assessment, "signs_of_compromise"),
            horizontal=True,
            key=f"assessment_signs_of_compromise_{incident_id}",
        )
        submitted = st.form_submit_button(
            "Save assessment",
            icon=":material/save:",
            type="primary",
        )

    if submitted:
        score = 0
        score += 1 if clicked_link == "Yes" else 0
        score += 2 if shared_information == "Yes" else 0
        score += 3 if signs_of_compromise == "Yes" else 0

        if score >= 3:
            priority = "High"
        elif score >= 1:
            priority = "Medium"
        else:
            priority = "Low"

        assessment = {
            "clicked_link": clicked_link,
            "shared_information": shared_information,
            "signs_of_compromise": signs_of_compromise,
            "score": score,
            "priority": priority,
        }
        st.session_state.assessments[incident_id] = assessment
        incident["Status"] = "Under Assessment"
        incident["Risk Level"] = priority
        incident["Assessment Notes"] = (
            f"Link or attachment opened: {clicked_link}; "
            f"Sensitive information shared: {shared_information}; "
            f"Signs of compromise: {signs_of_compromise}"
        )
        with st.container(key="assessment-success-feedback"):
            st.success(f"Assessment saved. Suggested priority: {priority}.")

    saved_assessment = st.session_state.assessments.get(incident_id)
    if saved_assessment:
        st.subheader("Assessment result", icon=":material/assignment_turned_in:")
        priority = saved_assessment["priority"]
        st.markdown(
            f"**Suggested priority:** {style.priority_icon(priority)} {priority}"
        )
        st.write(f"**Assessment score:** {saved_assessment['score']}")
        st.caption(
            "This prototype triage rating supports human review; it is not "
            "a definitive security finding."
        )

    st.divider()
    st.subheader("Incident actions", icon=":material/bolt:")
    with st.container(horizontal=True):
        st.button(
            "Reset assessment",
            icon=":material/restart_alt:",
            on_click=_reset_assessment,
            args=(incident, incident_id),
        )
        st.button(
            "Open response checklist",
            icon=":material/checklist:",
            type="primary",
            on_click=_open_checklist,
        )
        if incident["Status"] != "Resolved":
            st.button(
                "Mark as resolved",
                icon=":material/check_circle:",
                on_click=_mark_resolved,
                args=(incident,),
            )


if __name__ == "__main__":
    st.set_page_config(
        page_title="Assess incident",
        page_icon=":material/analytics:",
        layout="wide",
    )
    render_assessment_page()
