import hashlib
from io import BytesIO

import streamlit as st
from PIL import Image, UnidentifiedImageError

import style


def add_checklist_images(images_by_incident, incident_id, uploaded_files):
    images = images_by_incident.setdefault(incident_id, [])
    existing_hashes = {image["sha256"] for image in images}
    added = []
    rejected = []
    duplicates = []

    for uploaded_file in uploaded_files:
        image_data = uploaded_file.getvalue()
        try:
            with Image.open(BytesIO(image_data)) as image:
                image.verify()
        except (
            Image.DecompressionBombError,
            UnidentifiedImageError,
            OSError,
            ValueError,
        ):
            rejected.append(uploaded_file.name)
            continue

        image_hash = hashlib.sha256(image_data).hexdigest()
        if image_hash in existing_hashes:
            duplicates.append(uploaded_file.name)
            continue

        images.append(
            {
                "name": uploaded_file.name,
                "data": image_data,
                "sha256": image_hash,
            }
        )
        existing_hashes.add(image_hash)
        added.append(uploaded_file.name)

    return added, rejected, duplicates


def remove_checklist_image(images_by_incident, incident_id, image_hash):
    images = images_by_incident.get(incident_id, [])
    images_by_incident[incident_id] = [
        image for image in images if image["sha256"] != image_hash
    ]
    if not images_by_incident[incident_id]:
        del images_by_incident[incident_id]


def _assessment_options(incident, index):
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
    return incident_id, f"{incident_id} - {title}"


def _go_to_assessment():
    st.session_state["main_navigation"] = "Assess an incident"


def render_checklist_page():
    st.session_state.setdefault("incidents", [])
    st.session_state.setdefault("assessments", {})
    st.session_state.setdefault("checklists", {})
    st.session_state.setdefault("checklist_images", {})
    st.session_state.setdefault("checklist_image_upload_revision", {})

    incidents = st.session_state.incidents
    st.header("Response checklist", icon=":material/checklist:")
    st.caption(
        "Track response actions for each incident. Checklist progress is "
        "saved in your current app session."
    )

    if not incidents:
        st.info("Report an incident before opening the response checklist.")
        return

    incident_by_id = {}
    choices = []
    for index, incident in enumerate(incidents):
        incident_id, label = _assessment_options(incident, index)
        incident_by_id[incident_id] = incident
        choices.append(label)

    selected_label = st.selectbox(
        "Choose an incident",
        choices,
        key="checklist_incident",
    )
    incident_id = selected_label.split(" - ", 1)[0]
    incident = incident_by_id[incident_id]
    assessment = st.session_state.assessments.get(incident_id)

    if not assessment:
        st.warning("Assess this incident first, then return to its checklist.")
        st.button(
            "Go to assessment",
            icon=":material/analytics:",
            type="primary",
            on_click=_go_to_assessment,
        )
        return

    priority = assessment.get(
        "priority",
        incident.get("Risk Level", "Not assessed"),
    )
    st.write(f"**Incident:** {incident.get('Title', incident.get('title', 'Untitled incident'))}")
    st.markdown(
        f"**Suggested priority:** {style.priority_icon(priority)} {priority}"
    )

    st.subheader("Incident pictures", icon=":material/photo_library:")
    st.caption(
        "Add image evidence for this incident. Pictures are kept in the current "
        "app session and are not saved to disk."
    )
    upload_revision = st.session_state.checklist_image_upload_revision.get(
        incident_id,
        0,
    )
    with st.form(f"checklist_image_form_{incident_id}_{upload_revision}"):
        uploaded_images = st.file_uploader(
            "Choose pictures",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key=f"checklist_image_upload_{incident_id}_{upload_revision}",
            max_upload_size=10,
        )
        submitted_images = st.form_submit_button(
            "Add pictures",
            icon=":material/add_photo_alternate:",
        )

    if submitted_images:
        added, rejected, duplicates = add_checklist_images(
            st.session_state.checklist_images,
            incident_id,
            uploaded_images,
        )
        st.session_state.checklist_image_upload_revision[incident_id] = (
            upload_revision + 1
        )
        if added:
            st.success(f"Added {len(added)} picture(s).")
        if rejected:
            st.error(
                "These files could not be read as valid pictures: "
                + ", ".join(rejected)
            )
        if duplicates:
            st.info("Skipped duplicate picture(s): " + ", ".join(duplicates))
        if not uploaded_images:
            st.info("Choose at least one picture before adding.")

    incident_images = st.session_state.checklist_images.get(incident_id, [])
    if incident_images:
        st.write(f"**Attached pictures:** {len(incident_images)}")
        image_columns = st.columns(3)
        for index, image in enumerate(incident_images):
            with image_columns[index % len(image_columns)].container(border=True):
                st.image(
                    image["data"],
                    caption=image["name"],
                    alt=f"Picture attached to incident {incident_id}",
                    width="stretch",
                )
                st.button(
                    "Remove picture",
                    key=f"remove_checklist_image_{incident_id}_{image['sha256']}",
                    on_click=remove_checklist_image,
                    args=(
                        st.session_state.checklist_images,
                        incident_id,
                        image["sha256"],
                    ),
                )

    st.divider()
    tasks = [
        ("notify_security", "Notify the incident lead or IT security team."),
        ("preserve_email", "Preserve the suspicious email and relevant details."),
        ("remove_message", "Remove or quarantine the suspicious message."),
        ("block_sender", "Block the sender or malicious domain where appropriate."),
    ]

    credentials_exposed = (
        incident.get("Entered Credentials") in ("Yes", "Not sure")
        or assessment.get("shared_information") in ("Yes", "Not sure")
    )
    if credentials_exposed:
        tasks.extend(
            [
                ("secure_account", "Contact IT to secure affected accounts."),
                ("review_signins", "Review account sign-in activity with IT."),
            ]
        )

    attachment_opened = incident.get("Opened Attachment") in ("Yes", "Not sure")
    account_compromised = assessment.get("signs_of_compromise") in (
        "Yes",
        "Not sure",
    )
    if attachment_opened or account_compromised:
        tasks.extend(
            [
                ("check_device", "Ask IT to check affected devices and accounts."),
                ("contain_device", "Follow IT guidance to isolate affected devices."),
            ]
        )

    if incident.get("Payment Made") in ("Yes", "Not sure"):
        tasks.extend(
            [
                ("notify_finance", "Notify the finance team about the payment."),
                ("payment_recovery", "Ask finance to review possible payment recovery."),
            ]
        )

    tasks.extend(
        [
            ("record_actions", "Record actions taken, who took them, and when."),
            ("notify_staff", "Tell affected staff what to do next using approved channels."),
        ]
    )

    completed = st.session_state.checklists.setdefault(incident_id, [])
    st.subheader("Checklist", icon=":material/checklist:")
    for task_key, task_label in tasks:
        checked = st.checkbox(
            task_label,
            value=task_label in completed,
            key=f"checklist_{incident_id}_{task_key}",
        )
        if checked and task_label not in completed:
            completed.append(task_label)
        elif not checked and task_label in completed:
            completed.remove(task_label)

    completed_count = sum(task_label in completed for _, task_label in tasks)
    st.progress(
        completed_count / len(tasks),
        text=f"{completed_count} of {len(tasks)} actions complete",
    )

    if completed_count == len(tasks):
        with st.container(key="checklist-success-feedback"):
            st.success("All response actions on this checklist are complete.")

    st.caption(
        "This checklist supports human response. Follow your organisation's "
        "procedures and seek qualified IT support when needed."
    )
