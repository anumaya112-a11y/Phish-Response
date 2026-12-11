import streamlit as st
from datetime import date, datetime


def render_report_page():
    st.session_state.setdefault("incidents", [])

    st.header("Report a suspicious email", icon=":material/mail:")
    st.write(
        "Use this form to report a suspicious email. "
        "Provide as much information as possible."
    )
    st.info(
        "If you believe your account has been compromised, "
        "contact your IT support team immediately."
    )

    with st.form("incident_report_form", border=True):
        st.subheader("Incident details", icon=":material/mail:")

        incident_title = st.text_input(
            "Incident title",
            placeholder="For example, suspicious invoice email",
        )
        incident_date = st.date_input(
            "Date the email was received",
            value=date.today(),
        )
        employee_name = st.text_input(
            "Employee name or department",
            placeholder="For example, Finance Department",
        )
        sender_email = st.text_input(
            "Sender email address",
            placeholder="For example, sender@example.com",
        )
        email_subject = st.text_input(
            "Email subject",
            placeholder="For example, urgent payment required",
        )
        email_description = st.text_area(
            "Describe the suspicious email",
            placeholder="Explain why the email seems suspicious.",
        )

        st.divider()
        st.subheader("What happened?", icon=":material/ads_click:")
        clicked_link = st.radio(
            "Did you click a link in the email?",
            ["No", "Yes", "Not sure"],
            horizontal=True,
        )
        opened_attachment = st.radio(
            "Did you open an attachment?",
            ["No", "Yes", "Not sure"],
            horizontal=True,
        )
        entered_credentials = st.radio(
            "Did you enter your password or other credentials?",
            ["No", "Yes", "Not sure"],
            horizontal=True,
        )
        payment_made = st.radio(
            "Did you make or authorise a payment?",
            ["No", "Yes", "Not sure"],
            horizontal=True,
        )
        submitted = st.form_submit_button(
            "Submit incident report",
            icon=":material/send:",
            type="primary",
        )

    if submitted:
        if not incident_title.strip():
            st.error("Please enter an incident title.")
        elif not employee_name.strip():
            st.error("Please enter your name or department.")
        elif not email_description.strip():
            st.error("Please describe the suspicious email.")
        else:
            incident_id = datetime.now().strftime("PH-%Y%m%d-%H%M%S")
            incident = {
                "Incident ID": incident_id,
                "Title": incident_title.strip(),
                "Date Received": str(incident_date),
                "Reported By": employee_name.strip(),
                "Sender Email": sender_email.strip(),
                "Email Subject": email_subject.strip(),
                "Description": email_description.strip(),
                "Clicked Link": clicked_link,
                "Opened Attachment": opened_attachment,
                "Entered Credentials": entered_credentials,
                "Payment Made": payment_made,
                "Status": "Reported",
                "Risk Level": "Not assessed",
                "Assessment Notes": "",
                "Resolved By": "",
                "Resolution Notes": "",
            }
            st.session_state.incidents.append(incident)
            with st.container(key="report-success-feedback"):
                st.success(f"Incident {incident_id} submitted successfully.")
            st.write("The incident is now available on every page.")