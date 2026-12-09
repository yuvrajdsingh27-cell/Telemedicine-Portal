"""CareSphere — premium telemedicine portal built with Streamlit.

Run locally:   streamlit run app.py
Deploy:        push to GitHub → share.streamlit.io → New app → app.py
"""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from core import config

st.set_page_config(
    page_title=f"{config.APP_NAME} · Telemedicine",
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

from core import auth, comms, db, nav, ui  # noqa: E402
from views import auth_page  # noqa: E402
from views.admin import dashboard as admin_dashboard  # noqa: E402
from views.admin import management  # noqa: E402
from views.common import messages, notifications, profile, video  # noqa: E402
from views.doctor import appointments as doctor_appointments  # noqa: E402
from views.doctor import consult, patients, schedule  # noqa: E402
from views.doctor import dashboard as doctor_dashboard  # noqa: E402
from views.patient import appointments as patient_appointments  # noqa: E402
from views.patient import billing, find_doctor, prescriptions, records, symptom_checker, vitals  # noqa: E402
from views.patient import dashboard as patient_dashboard  # noqa: E402

ASSETS = Path(__file__).parent / "assets"


@st.cache_resource(show_spinner="Preparing your secure workspace…")
def bootstrap() -> bool:
    db.init_db()
    return True


def _page(fn, title: str, icon: str, path: str, default: bool = False) -> st.Page:
    return st.Page(fn, title=title, icon=icon, url_path=path, default=default)


def build_pages(user: dict) -> tuple[dict, dict]:
    unread_m = comms.unread_messages(user["id"])
    unread_n = comms.unread_notifications(user["id"])
    msg_title = f"Messages ({unread_m})" if unread_m else "Messages"
    note_title = f"Notifications ({unread_n})" if unread_n else "Notifications"

    reg: dict[str, st.Page] = {
        "messages": _page(messages.render, msg_title, ":material/forum:", "messages"),
        "notifications": _page(notifications.render, note_title, ":material/notifications:", "notifications"),
        "profile": _page(profile.render, "Profile & settings", ":material/manage_accounts:", "profile"),
    }
    role = user["role"]
    if role == "patient":
        reg.update({
            "home": _page(patient_dashboard.render, "Dashboard", ":material/space_dashboard:", "dashboard", True),
            "find_doctor": _page(find_doctor.render, "Find a doctor", ":material/person_search:", "find-doctor"),
            "appointments": _page(patient_appointments.render, "Appointments", ":material/calendar_month:", "appointments"),
            "video": _page(video.render, "Video consult", ":material/video_call:", "video"),
            "symptoms": _page(symptom_checker.render, "Symptom checker", ":material/psychology_alt:", "symptoms"),
            "vitals": _page(vitals.render, "Vitals", ":material/monitor_heart:", "vitals"),
            "records": _page(records.render, "Health records", ":material/folder_shared:", "records"),
            "prescriptions": _page(prescriptions.render, "Prescriptions", ":material/prescriptions:", "prescriptions"),
            "billing": _page(billing.render, "Billing", ":material/receipt_long:", "billing"),
        })
        sections = {
            "": [reg["home"]],
            "Care": [reg["find_doctor"], reg["appointments"], reg["video"], reg["symptoms"]],
            "My health": [reg["vitals"], reg["records"], reg["prescriptions"]],
            "Account": [reg["messages"], reg["notifications"], reg["billing"], reg["profile"]],
        }
    elif role == "doctor":
        reg.update({
            "home": _page(doctor_dashboard.render, "Dashboard", ":material/space_dashboard:", "dashboard", True),
            "appointments": _page(doctor_appointments.render, "Appointments", ":material/calendar_month:", "appointments"),
            "consult": _page(consult.render, "Consultation room", ":material/clinical_notes:", "consult"),
            "video": _page(video.render, "Video calls", ":material/video_call:", "video"),
            "patients": _page(patients.render, "My patients", ":material/groups:", "patients"),
            "schedule": _page(schedule.render, "Schedule", ":material/edit_calendar:", "schedule"),
        })
        sections = {
            "": [reg["home"]],
            "Practice": [reg["appointments"], reg["consult"], reg["video"], reg["patients"], reg["schedule"]],
            "Account": [reg["messages"], reg["notifications"], reg["profile"]],
        }
    else:
        reg.update({
            "home": _page(admin_dashboard.render, "Analytics", ":material/monitoring:", "dashboard", True),
            "users": _page(management.users_page, "Users", ":material/manage_accounts:", "users"),
            "verify": _page(management.verification_page, "Doctor verification", ":material/verified_user:", "verification"),
            "all_appts": _page(management.appointments_page, "Appointments", ":material/event_note:", "all-appointments"),
            "audit": _page(management.audit_page, "Audit log", ":material/policy:", "audit"),
        })
        sections = {
            "": [reg["home"]],
            "Manage": [reg["users"], reg["verify"], reg["all_appts"], reg["audit"]],
            "Account": [reg["notifications"], reg["profile"]],
        }
    return sections, reg


def sidebar(user: dict) -> None:
    with st.sidebar:
        role_icon = {"patient": "person", "doctor": "stethoscope", "admin": "admin_panel_settings"}[user["role"]]
        ui.html_block(
            f'<div class="cs-user">{ui.avatar(user["full_name"], user["avatar_color"], 40)}'
            f'<div><div class="n">{ui.esc(user["full_name"])}</div>'
            f'<div class="r">{ui.icon(role_icon, 13)} {ui.esc(user["role"])}</div></div></div>'
        )
        if st.button("Sign out", icon=":material/logout:", width="stretch", key="logout"):
            auth.logout()
            st.rerun()
        st.caption(f"Emergency? Call **{config.EMERGENCY_NUMBER}**")


def main() -> None:
    bootstrap()
    ui.inject_css()

    user = auth.current_user()
    if user is None:
        pg = st.navigation([st.Page(auth_page.render, title="Sign in", icon=":material/login:", url_path="login",
                                    default=True)], position="hidden")
        pg.run()
        return

    st.logo(str(ASSETS / "logo.svg"), size="large", icon_image=str(ASSETS / "icon.svg"))
    sections, registry = build_pages(user)
    nav.register(registry)
    pg = st.navigation(sections)
    sidebar(user)
    pg.run()


main()
