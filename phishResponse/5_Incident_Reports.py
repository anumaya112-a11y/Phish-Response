import csv
import io
import re
from datetime import datetime

import streamlit as st

import style


def _incident_reference(incident, index):
    return (
        incident.get("Incident ID")
        or incident.get("id")
        or f"PH-{index + 1}"
    )


def _csv_report(incident, assessment, assignment, completed_actions):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Section", "Field", "Value"])

    for key, value in incident.items():
        writer.writerow(["Incident", key, value])
    for key, value in assessment.items():
        writer.writerow(["Assessment", key, value])
    for key, value in assignment.items():
        writer.writerow(["Responsibility", key, value])
    for action in completed_actions:
        writer.writerow(["Checklist", "Completed action", action])

    return output.getvalue()


def _text_report(incident, incident_id, assessment, assignment, completed_actions):
    lines = [
        "PhishResponse incident report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "INCIDENT",
        f"Reference: {incident_id}",
        f"Title: {incident.get('Title', incident.get('title', 'Untitled incident'))}",
        f"Status: {incident.get('Status', 'Reported')}",
        f"Date received: {incident.get('Date Received', 'Not recorded')}",
        f"Reported by: {incident.get('Reported By', incident.get('reporter', 'Not provided'))}",
        f"Sender: {incident.get('Sender Email', 'Not provided')}",
        f"Subject: {incident.get('Email Subject', 'Not provided')}",
        f"Description: {incident.get('Description', incident.get('description', 'Not provided'))}",
        "",
        "ASSESSMENT",
    ]

    if assessment:
        lines.extend(
            [
                f"Suggested priority: {assessment.get('priority', 'Not set')}",
                f"Link or attachment: {assessment.get('clicked_link', 'Not recorded')}",
                f"Sensitive information shared: {assessment.get('shared_information', 'Not recorded')}",
                f"Signs of compromise: {assessment.get('signs_of_compromise', 'Not recorded')}",
                f"Score: {assessment.get('score', 'Not recorded')}",
            ]
        )
    else:
        lines.append("Not assessed yet.")

    lines.extend(["", "RESPONSIBILITY"])
    if assignment:
        lines.extend(
            [
                f"Responsible role: {assignment.get('role', 'Not assigned')}",
                f"Assigned person: {assignment.get('person') or 'Not specified'}",
                f"Follow-up action: {assignment.get('follow_up') or 'Not recorded'}",
            ]
        )
    else:
        lines.append("No responsibility assigned.")

    lines.extend(["", "COMPLETED CHECKLIST ACTIONS"])
    if completed_actions:
        lines.extend(f"- {action}" for action in completed_actions)
    else:
        lines.append("No checklist actions completed.")

    return "\n".join(lines)


def _go_to_report_form():
    st.session_state["main_navigation"] = "Report an incident"


def _mark_resolved(incident):
    incident["Status"] = "Resolved"
    incident["Resolved At"] = datetime.now().isoformat(timespec="minutes")


def render_incident_reports_page():
    st.session_state.setdefault("incidents", [])
    st.session_state.setdefault("assessments", {})
    st.session_state.setdefault("assignments", {})
    st.session_state.setdefault("checklists", {})

    incidents = st.session_state.incidents
    st.header("Incident reports", icon=":material/description:")
    st.caption(
        "Review incident details, response progress, and download a report."
    )

    if not incidents:
        st.info("No incident reports are available yet.")
        st.button(
            "Report an incident",
            icon=":material/add:",
            type="primary",
            on_click=_go_to_report_form,
        )
        return

    incident_by_id = {}
    choices = []
    for index, incident in enumerate(incidents):
        incident_id = _incident_reference(incident, index)
        title = incident.get(
            "Title",
            incident.get("title", incident.get("description", "Untitled incident")),
        )
        incident.setdefault("Incident ID", incident_id)
        incident_by_id[incident_id] = incident
        choices.append(f"{incident_id} - {title}")

    selected_choice = st.selectbox(
        "Select an incident",
        choices,
        key="report_incident",
    )
    incident_id = selected_choice.split(" - ", 1)[0]
    incident = incident_by_id[incident_id]
    assessment = st.session_state.assessments.get(incident_id, {})
    assignment = st.session_state.assignments.get(incident_id, {})
    completed_actions = st.session_state.checklists.get(incident_id, [])
    priority = assessment.get(
        "priority",
        incident.get("Risk Level", "Not assessed"),
    )

    title = incident.get("Title", incident.get("title", "Untitled incident"))
    st.subheader(title, icon=":material/mail:")
    st.caption(f"Reference: {incident_id}")

    status_col, priority_col, actions_col = st.columns(3)
    status = incident.get("Status", "Reported")
    status_col.metric(f"{style.status_icon(status)} Status", status, border=True)
    if incident.get("Status") == "Resolved":
        with st.container(key="resolved-success-feedback"):
            st.success(f"Incident {incident_id} is resolved.")
    priority_col.metric(
        f"{style.priority_icon(priority)} Suggested priority",
        priority,
        border=True,
    )
    actions_col.metric(
        "Actions completed",
        len(completed_actions),
        border=True,
    )

    details_col, assessment_col = st.columns(2)
    with details_col.container(border=True):
        st.subheader("Incident details", icon=":material/mail:")
        st.table(
            {
                "Date received": incident.get("Date Received", "Not recorded"),
                "Reported by": incident.get(
                    "Reported By",
                    incident.get("reporter", "Not provided"),
                ),
                "Sender": incident.get("Sender Email", "Not provided"),
                "Email subject": incident.get("Email Subject", "Not provided"),
                "Link clicked": incident.get("Clicked Link", "Not recorded"),
                "Attachment opened": incident.get("Opened Attachment", "Not recorded"),
                "Credentials entered": incident.get("Entered Credentials", "Not recorded"),
                "Payment made": incident.get("Payment Made", "Not recorded"),
            },
            alt="Incident email and report details",
        )
        st.markdown("**Description**")
        st.write(
            incident.get("Description", incident.get("description", "Not provided"))
        )

    with assessment_col.container(border=True):
        st.subheader("Assessment", icon=":material/analytics:")
        if assessment:
            st.table(
                {
                    "Link clicked or attachment opened": assessment.get(
                        "clicked_link",
                        "Not recorded",
                    ),
                    "Sensitive information shared": assessment.get(
                        "shared_information",
                        "Not recorded",
                    ),
                    "Possible account or device compromise": assessment.get(
                        "signs_of_compromise",
                        "Not recorded",
                    ),
                    "Score": str(assessment.get("score", "Not recorded")),
                },
                alt="Incident assessment answers",
            )
        else:
            st.info("This incident has not been assessed yet.")

    assignment_col, checklist_col = st.columns(2)
    with assignment_col.container(border=True):
        st.subheader("Responsibility", icon=":material/groups:")
        if assignment:
            st.write(f"**Role:** {assignment.get('role', 'Not assigned')}")
            st.write(
                f"**Assigned person:** {assignment.get('person') or 'Not specified'}"
            )
            st.write(
                f"**Follow-up:** {assignment.get('follow_up') or 'Not recorded'}"
            )
        else:
            st.info("No responsibility has been assigned.")

    with checklist_col.container(border=True):
        st.subheader("Response progress", icon=":material/checklist:")
        if completed_actions:
            for action in completed_actions:
                st.markdown(f"- {action}")
        else:
            st.caption("No checklist actions completed yet.")

    safe_reference = re.sub(r"[^A-Za-z0-9._-]", "_", incident_id)
    text_report = _text_report(
        incident,
        incident_id,
        assessment,
        assignment,
        completed_actions,
    )
    with st.container(horizontal=True):
        st.download_button(
            "Download CSV",
            data=_csv_report(
                incident,
                assessment,
                assignment,
                completed_actions,
            ),
            file_name=f"incident_report_{safe_reference}.csv",
            mime="text/csv",
            icon=":material/download:",
        )
        st.download_button(
            "Download text report",
            data=text_report,
            file_name=f"incident_report_{safe_reference}.txt",
            mime="text/plain",
            icon=":material/article:",
        )
        if incident.get("Status") != "Resolved":
            st.button(
                "Mark as resolved",
                icon=":material/check_circle:",
                on_click=_mark_resolved,
                args=(incident,),
            )

    st.caption(
        "Reports use current session data. Downloading creates a local copy; "
        "it does not send the report to anyone."
    )


if __name__ == "__main__":
    st.set_page_config(
        page_title="Incident reports",
        page_icon=":material/description:",
        layout="wide",
    )
    render_incident_reports_page()
