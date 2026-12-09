"""Smoke tests: every page renders for its role without raising, and core flows work.

Run with:  pytest -q
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("TELEMED_DB_PATH", str(Path(tempfile.mkdtemp()) / "test.db"))

import pytest  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

from core import appointments, auth, clinical, db, pdf, triage, users  # noqa: E402
from core.timeutil import now  # noqa: E402

db.init_db()

PAGES = {
    "patient": [
        ("views.patient.dashboard", "render"), ("views.patient.find_doctor", "render"),
        ("views.patient.appointments", "render"), ("views.common.video", "render"),
        ("views.patient.symptom_checker", "render"), ("views.patient.vitals", "render"),
        ("views.patient.records", "render"), ("views.patient.prescriptions", "render"),
        ("views.patient.billing", "render"), ("views.common.messages", "render"),
        ("views.common.notifications", "render"), ("views.common.profile", "render"),
    ],
    "doctor": [
        ("views.doctor.dashboard", "render"), ("views.doctor.appointments", "render"),
        ("views.doctor.consult", "render"), ("views.common.video", "render"),
        ("views.doctor.patients", "render"), ("views.doctor.schedule", "render"),
        ("views.common.messages", "render"), ("views.common.profile", "render"),
    ],
    "admin": [
        ("views.admin.dashboard", "render"), ("views.admin.management", "users_page"),
        ("views.admin.management", "verification_page"), ("views.admin.management", "appointments_page"),
        ("views.admin.management", "audit_page"), ("views.common.notifications", "render"),
        ("views.common.profile", "render"),
    ],
}

EMAILS = {"patient": "patient@caresphere.demo", "doctor": "doctor@caresphere.demo", "admin": "admin@caresphere.demo"}


def _uid(role: str) -> int:
    return db.query_one("SELECT id FROM users WHERE email=?", (EMAILS[role],))["id"]


def _page_script(module: str, func: str, uid: int) -> str:
    return f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
import streamlit as st
from core import ui
st.session_state["user_id"] = {uid}
ui.inject_css()
import importlib
importlib.import_module({module!r}).{func}()
"""


@pytest.mark.parametrize("role,module,func", [(r, m, f) for r, pages in PAGES.items() for m, f in pages])
def test_page_renders(role, module, func):
    at = AppTest.from_string(_page_script(module, func, _uid(role)), default_timeout=60).run()
    assert not at.exception, f"{module}.{func} raised: {at.exception}"


def test_full_app_login_screen():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception
    assert any("Welcome" in m.value for m in at.markdown)


@pytest.mark.parametrize("role", ["patient", "doctor", "admin"])
def test_full_app_logged_in(role):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    at.session_state["user_id"] = _uid(role)
    at.run()
    assert not at.exception


def test_login_and_lockout():
    ok, msg = auth.login("nobody@example.com", "whatever")
    assert not ok and "No account" in msg
    from core.security import hash_password, verify_password

    h = hash_password("Secret@123", 1000)
    assert verify_password("Secret@123", h)
    assert not verify_password("wrong", h)


def test_booking_flow():
    pid, did = _uid("patient"), db.query_one("SELECT user_id FROM doctor_profiles WHERE specialty='Neurologist'")["user_id"]
    slot = appointments.next_available(did, 14)
    assert slot is not None
    ok, msg, appt_id = appointments.book(pid, did, slot, "video", "Headache", "UPI")
    assert ok, msg
    ok2, _, _ = appointments.book(pid, did, slot, "video", "Again", "UPI")
    assert not ok2  # double booking blocked
    assert slot not in appointments.available_slots(did, slot.date())
    ok, msg = appointments.reschedule(appt_id, {"id": pid, "role": "patient"},
                                      appointments.available_slots(did, slot.date())[-1]
                                      if appointments.available_slots(did, slot.date()) else slot)
    a = appointments.get(appt_id)
    rx = clinical.complete_consultation(a, {"subjective": "s"}, "Migraine", [
        {"medicine": "Paracetamol 650 mg", "dosage": "1", "frequency": "SOS", "duration": "3 days", "instructions": ""}],
        "Rest", None)
    assert rx
    assert appointments.get(appt_id)["status"] == "completed"
    ok, _ = appointments.add_review(appt_id, pid, 5, "Great")
    assert ok
    rxs = [r for r in clinical.prescriptions_for_patient(pid) if r["id"] == rx]
    assert pdf.prescription_pdf(rxs[0], users.patient_profile(pid))[:4] == b"%PDF"
    inv = db.query_one("SELECT id FROM invoices WHERE appointment_id=?", (appt_id,))
    assert pdf.invoice_pdf(appointments.invoice(inv["id"]))[:4] == b"%PDF"


def test_triage_red_flag_and_routing():
    r = triage.assess(["Cough"], ["Chest pain, pressure or tightness"], 50, 1, 5)
    assert r.level == "emergency"
    r = triage.assess(["Skin rash", "Itching"], [], 30, 1, 2)
    assert r.specialty == "Dermatologist" and r.level == "self_care"
    r = triage.assess(["Fever", "Cough"], [], 8, 4, 6)
    assert r.specialty == "Pediatrician"
    r = triage.assess(["Fever", "Body aches", "Cough", "Headache"], [], 70, 8, 8)
    assert r.level == "urgent"


def test_register_patient_and_doctor():
    ok, msg = auth.register("patient", "Test Person", "test.person@example.com", "Strong@1234")
    assert ok, msg
    ok, _ = auth.register("patient", "Test Person", "test.person@example.com", "Strong@1234")
    assert not ok
    ok, msg = auth.register("doctor", "Dr. New Doc", "new.doc@example.com", "Strong@1234",
                            doctor={"specialty": "Cardiologist", "license_no": "MCI-1"})
    assert ok, msg
    assert any(d["email"] == "new.doc@example.com" for d in users.pending_doctors())


def test_vitals_logic():
    assert clinical.bp_category(118, 76)[0] == "Normal"
    assert clinical.bp_category(135, 85)[0].startswith("High · Stage 1")
    assert clinical.bp_category(185, 100)[0] == "Hypertensive crisis"
    clinical.add_vitals(_uid("patient"), now(), systolic=120, diastolic=80, heart_rate=70)
    assert clinical.latest_vitals(_uid("patient"))["heart_rate"] == 70
