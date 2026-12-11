import runpy
from io import BytesIO
from types import SimpleNamespace

from PIL import Image
from streamlit.testing.v1 import AppTest


def test_checklist_images_validate_deduplicate_and_scope_to_incident():
    checklist_functions = runpy.run_path("3_Response_Checklist.py")
    add_images = checklist_functions["add_checklist_images"]
    remove_image = checklist_functions["remove_checklist_image"]
    buffer = BytesIO()
    Image.new("RGB", (2, 2), color="blue").save(buffer, format="PNG")
    image_data = buffer.getvalue()
    valid_image = SimpleNamespace(
        name="evidence.png",
        getvalue=lambda: image_data,
    )
    invalid_image = SimpleNamespace(
        name="broken.png",
        getvalue=lambda: b"not an image",
    )
    images_by_incident = {}

    added, rejected, duplicates = add_images(
        images_by_incident,
        "PH-TEST",
        [valid_image, invalid_image],
    )

    assert added == ["evidence.png"]
    assert rejected == ["broken.png"]
    assert duplicates == []
    assert len(images_by_incident["PH-TEST"]) == 1

    added, rejected, duplicates = add_images(
        images_by_incident,
        "PH-TEST",
        [valid_image],
    )

    assert added == []
    assert rejected == []
    assert duplicates == ["evidence.png"]
    assert len(images_by_incident["PH-TEST"]) == 1

    add_images(images_by_incident, "PH-OTHER", [valid_image])
    assert len(images_by_incident["PH-OTHER"]) == 1

    remove_image(
        images_by_incident,
        "PH-TEST",
        images_by_incident["PH-TEST"][0]["sha256"],
    )
    assert "PH-TEST" not in images_by_incident


def test_dashboard_loads():
    at = AppTest.from_file("app.py", default_timeout=10).run()

    assert not at.exception
    assert len(at.get("image")) == 1
    assert at.metric[0].value == "0"
    assert at.metric[1].value == "0"
    assert at.metric[2].value == "0"


def test_dark_mode_toggle_preserves_navigation():
    at = AppTest.from_file("app.py", default_timeout=10).run()

    at.toggle(key="dark_mode").set_value(True).run()

    assert not at.exception
    assert at.session_state["dark_mode"] is True
    assert at.session_state["main_navigation"] == "Dashboard"


def test_report_and_assessment_workflow():
    at = AppTest.from_file("app.py", default_timeout=10).run()

    at.radio[0].set_value("Report an incident").run()
    at.text_input[0].set_value("Suspicious invoice")
    at.text_input[1].set_value("Finance Department")
    at.text_input[2].set_value("invoice@example.com")
    at.text_input[3].set_value("Urgent invoice")
    at.text_area[0].set_value("An unexpected invoice requested urgent payment.")
    at.radio[0].set_value("Yes")
    at.radio[1].set_value("No")
    at.radio[2].set_value("No")
    at.radio[3].set_value("Yes")
    at.form_submit_button[0].click().run()

    assert not at.exception
    assert at.success
    assert at.session_state["incidents"][0]["Title"] == "Suspicious invoice"


def test_assessment_saves_shared_incident_and_opens_checklist():
    at = AppTest.from_file("app.py", default_timeout=10).run(timeout=10)
    at.session_state["incidents"] = [
        {
            "Incident ID": "PH-TEST",
            "Title": "Suspicious invoice",
            "Description": "Unexpected payment request",
            "Status": "Reported",
            "Risk Level": "Not assessed",
        }
    ]
    at.radio(key="main_navigation").set_value("Assess an incident").run(timeout=10)

    at.radio(key="assessment_clicked_link_PH-TEST").set_value("Yes")
    at.radio(key="assessment_shared_information_PH-TEST").set_value("Yes")
    at.radio(key="assessment_signs_of_compromise_PH-TEST").set_value("Yes")
    at.form_submit_button[0].click().run(timeout=10)

    incident = at.session_state["incidents"][0]
    assert not at.exception
    assert incident["Status"] == "Under Assessment"
    assert incident["Risk Level"] == "High"

    next(
        button
        for button in at.button
        if button.label == "Open response checklist"
    ).click().run(timeout=10)

    assert not at.exception
    assert at.session_state["main_navigation"] == "Response checklist"
    assert at.checkbox(key="checklist_PH-TEST_notify_security")

    at.checkbox(key="checklist_PH-TEST_notify_security").check().run(timeout=10)

    assert not at.exception
    assert (
        "Notify the incident lead or IT security team."
        in at.session_state["checklists"]["PH-TEST"]
    )


def test_responsibilities_assign_and_clear_for_shared_incident():
    at = AppTest.from_file("app.py", default_timeout=10).run(timeout=10)
    at.session_state["incidents"] = [
        {
            "Incident ID": "PH-OWNER",
            "Title": "Suspicious attachment",
            "Description": "Unexpected attachment",
            "Status": "Under Assessment",
            "Risk Level": "High",
        }
    ]
    at.session_state["assessments"] = {
        "PH-OWNER": {"priority": "High", "score": 4}
    }
    at.radio(key="main_navigation").set_value("Responsibilities").run(timeout=10)

    at.selectbox(key="responsibility_role_PH-OWNER").select("IT Support")
    at.text_input(key="responsibility_person_PH-OWNER").set_value("Alex")
    at.text_area(key="responsibility_follow_up_PH-OWNER").set_value(
        "Review the affected device."
    )
    at.form_submit_button[0].click().run(timeout=10)

    assert not at.exception
    assert at.session_state["assignments"]["PH-OWNER"]["role"] == "IT Support"
    assert at.session_state["assignments"]["PH-OWNER"]["person"] == "Alex"
    assert (
        at.session_state["assignments"]["PH-OWNER"]["follow_up"]
        == "Review the affected device."
    )

    next(
        button
        for button in at.button
        if button.label == "Clear assignment"
    ).click().run(timeout=10)

    assert not at.exception
    assert "PH-OWNER" not in at.session_state["assignments"]


def test_incident_report_shows_shared_data_and_resolves():
    at = AppTest.from_file("app.py", default_timeout=30).run(timeout=30)
    incident = {
        "Incident ID": "PH-REPORT",
        "Title": "Suspicious attachment",
        "Description": "Unexpected file received",
        "Date Received": "2026-12-01",
        "Reported By": "Alex",
        "Sender Email": "sender@example.test",
        "Email Subject": "Review this file",
        "Clicked Link": "No",
        "Opened Attachment": "Yes",
        "Entered Credentials": "No",
        "Payment Made": "No",
        "Status": "Under Assessment",
        "Risk Level": "High",
    }
    at.session_state["incidents"] = [incident]
    at.session_state["assessments"] = {
        "PH-REPORT": {
            "priority": "High",
            "clicked_link": "Yes",
            "shared_information": "No",
            "signs_of_compromise": "Yes",
            "score": 4,
        }
    }
    at.session_state["assignments"] = {
        "PH-REPORT": {
            "role": "IT Support",
            "person": "Jordan",
            "follow_up": "Check endpoint",
        }
    }
    at.session_state["checklists"] = {
        "PH-REPORT": ["Notify the incident lead or IT security team."]
    }
    at.radio(key="main_navigation").set_value("Incident reports").run(timeout=30)

    assert not at.exception
    assert [metric.value for metric in at.metric] == [
        "Under Assessment",
        "High",
        "1",
    ]
    assert [button.label for button in at.download_button] == [
        "Download CSV",
        "Download text report",
    ]

    next(
        button
        for button in at.button
        if button.label == "Mark as resolved"
    ).click().run(timeout=30)

    assert not at.exception
    assert incident["Status"] == "Resolved"
    assert "Resolved At" in incident
