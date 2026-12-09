# 🩺 CareSphere: Telemedicine Portal

A full-featured telemedicine platform built entirely in Python with Streamlit. It has separate workspaces for **patients**, **doctors** and **admins**, covering booking, payments, video consultations, e-prescriptions, vitals tracking, health records, secure messaging and platform analytics.

![Sign in](docs/screenshots/login.png)

---

## ✨ Features

### For patients
| | |
|---|---|
| **Find a doctor** | Search and filter by specialty, fee, rating and language. View doctor profiles and reviews and see the next available slot |
| **Book & pay** | Pick a date and time slot, then choose video, audio or chat. A demo checkout (UPI / card / net banking / wallet) shows the price with platform fee and GST |
| **Manage appointments** | Join, reschedule, cancel (full refund up to 2 h before the slot), view the consultation summary and rate the doctor |
| **Video consult** | Jitsi-powered rooms that open 15 min before the slot. You can join in the page or in a new tab, test your camera and mic, and send a quick message |
| **Symptom checker** | Rule-based triage that screens red flags (emergency → call 112), scores urgency and recommends a specialist. An optional **AI health assistant** is available (Anthropic Claude) |
| **Vitals tracker** | Log BP, heart rate, glucose, SpO₂, temperature and weight. Trend charts show normal-range bands and AHA BP categories, with alerts and CSV export |
| **Health records** | Upload PDFs, images or text reports, then preview, download or delete them. Doctors you consult can see them |
| **Prescriptions** | Download a branded PDF for each consultation and see your daily medicine schedule |
| **Billing** | GST invoices (PDF), spending insights and refund tracking |
| **Messages & notifications** | Secure doctor–patient chat with read receipts, plus a notification centre |

### For doctors
- **Dashboard**: today's agenda, earnings, consultation trends, consultation mix and latest reviews
- **Consultation room**: video, a full patient chart (allergies, conditions, vitals trend, history, shared records), **SOAP notes** and an **e-prescription builder** with quick-add templates and an allergy-conflict warning. One click completes the visit and sends notes and the PDF prescription to the patient
- **Appointments**: filter, start, cancel (auto-refund) and mark no-shows
- **My patients**: searchable panel with drill-down into visit history
- **Schedule**: weekly availability editor with a live free-slot preview

### For admins
- **Analytics**: patients, consultations, gross bookings, platform fees, daily appointment trend, channel mix, revenue by specialty, monthly revenue, top doctors and patients by city
- **Doctor verification**: approve or reject new doctors before they go live
- **User management**: search, filter, deactivate/reactivate and CSV export
- **All appointments**: monitor bookings and cancel with refund
- **Audit log**: every sign-in, booking and clinical action, with CSV export

### Under the hood
- PBKDF2-SHA256 salted password hashing, password strength rules and lockout after 5 failed attempts
- Role-based navigation (`st.navigation`), with each role seeing only its own pages
- SQLite with foreign keys, WAL mode and a unique index that prevents double-booking a slot
- Realistic demo data is generated on first launch: 13 doctors, 20+ patients, 4 months of history
- Custom design system: Inter and Plus Jakarta Sans fonts, a dark sidebar, gradient hero cards and Plotly charts
- Smoke tests for every page, plus a GitHub Actions CI workflow

| Patient dashboard | Doctor consultation room |
|---|---|
| ![](docs/screenshots/patient-dashboard.png) | ![](docs/screenshots/doctor-consultation.png) |
| **Find a doctor** | **Admin analytics** |
| ![](docs/screenshots/find-doctor.png) | ![](docs/screenshots/admin-analytics.png) |

---

## 🔑 Demo accounts

The sign-in page has one-click demo buttons, or you can use these:

| Role | Email | Password |
|---|---|---|
| Patient | `patient@caresphere.demo` | `Patient@123` |
| Doctor | `doctor@caresphere.demo` | `Doctor@123` |
| Admin | `admin@caresphere.demo` | `Admin@123` |

All other seeded doctors and patients use the password `Demo@123`.

---

## 🚀 Run locally

```bash
git clone https://github.com/<your-username>/telemedicine-portal.git
cd telemedicine-portal
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501. The database (`data/telemed.db`) is created and filled with demo data automatically on the first run. Delete that file at any time to start fresh.

---

## ☁️ Deploy with GitHub + Streamlit Community Cloud (free)

1. **Create a GitHub repository.** On github.com, click **New repository**, name it `telemedicine-portal`, and leave "Add a README" unticked.
2. **Push this folder:**
   ```bash
   cd telemedicine-portal
   git init
   git add .
   git commit -m "CareSphere telemedicine portal"
   git branch -M main
   git remote add origin https://github.com/<your-username>/telemedicine-portal.git
   git push -u origin main
   ```
   (Or drag-and-drop the files with **Add file → Upload files** on GitHub. Make sure the hidden `.streamlit` and `.github` folders are included.)
3. **Deploy.** Go to **[share.streamlit.io](https://share.streamlit.io)**, sign in with GitHub, click **Create app → Deploy a public app from GitHub**, and pick:
   - Repository: `<your-username>/telemedicine-portal`
   - Branch: `main`
   - Main file path: `app.py`
   - *Advanced settings →* Python 3.12 (recommended)
4. Click **Deploy**. In 2–3 minutes you'll get a public URL like `https://<your-app>.streamlit.app`.
5. *(Optional)* To turn on the AI assistant, go to **App → Settings → Secrets** and paste:
   ```toml
   ANTHROPIC_API_KEY = "sk-ant-..."
   ```

> **Note on data:** Streamlit Community Cloud has an ephemeral file system. The SQLite database resets (and re-seeds demo data) whenever the app restarts or goes to sleep. That's perfect for a demo. For real patients, use a managed database (see *Production checklist*).

### Docker (any cloud: Render, Railway, Fly.io, AWS, GCP, Azure)
```bash
docker build -t caresphere .
docker run -p 8501:8501 -v $(pwd)/data:/app/data caresphere
```

---

## ⚙️ Configuration

Everything lives in **`core/config.py`**:

| Setting | Default | What it does |
|---|---|---|
| `APP_NAME` | `CareSphere` | Brand name used across the UI, PDFs and video room names. Also update the text in `assets/logo.svg` |
| `TIMEZONE` | `Asia/Kolkata` | All scheduling happens in this time zone |
| `CURRENCY` | `₹` | Display currency |
| `PLATFORM_FEE` / `GST_RATE` | `49` / `18%` | Pricing breakdown on checkout and invoices |
| `REFUND_WINDOW_HOURS` | `2` | Full refund if cancelled earlier than this |
| `VIDEO_BASE_URL` | `https://meet.jit.si` | Any Jitsi-compatible server |
| `EMERGENCY_NUMBER` | `112` | Shown on emergency screens |
| `SPECIALTIES` | 12 specialties | Doctor categories |

Theme colours and fonts are in **`.streamlit/config.toml`**. Component styles are in **`core/ui.py`**.

---

## 🗂️ Project structure

```
telemedicine-portal/
├── app.py                     # Entry point: auth gate, role-based navigation, sidebar
├── requirements.txt
├── Dockerfile
├── .streamlit/
│   ├── config.toml            # Theme (colours, fonts, sidebar)
│   └── secrets.toml.example   # Optional API keys
├── core/                      # Business logic (no UI code)
│   ├── config.py              # Branding, locale, pricing, integrations
│   ├── db.py                  # SQLite schema + helpers
│   ├── security.py            # PBKDF2 hashing, validation
│   ├── auth.py                # Login, lockout, registration, sessions
│   ├── users.py               # Profiles, doctor directory, availability, admin
│   ├── appointments.py        # Slots, booking, payments, cancel/reschedule, reviews, invoices
│   ├── clinical.py            # Vitals, records, SOAP notes, prescriptions
│   ├── comms.py               # Messages, notifications, audit log
│   ├── analytics.py           # Dashboard aggregations
│   ├── triage.py              # Symptom triage engine
│   ├── ai.py                  # Optional Claude health assistant
│   ├── pdf.py                 # Prescription & invoice PDFs
│   ├── ui.py                  # Design system (CSS, cards, badges, charts)
│   ├── nav.py                 # Page registry & navigation helpers
│   ├── timeutil.py            # Time-zone aware helpers
│   └── seed.py                # Demo data
├── views/
│   ├── auth_page.py           # Sign in / create account
│   ├── patient/               # dashboard, find_doctor, appointments, symptom_checker,
│   │                          # vitals, records, prescriptions, billing
│   ├── doctor/                # dashboard, appointments, consult, patients, schedule
│   ├── admin/                 # dashboard, management (users, verification, appointments, audit)
│   └── common/                # video, messages, notifications, profile
├── assets/                    # Logo & icon (SVG)
├── docs/screenshots/
├── tests/test_smoke.py        # Every page renders for each role + core flows
└── .github/workflows/ci.yml   # Runs tests on every push
```

Run the tests with `pip install pytest && pytest -q`.

---

## 🏥 Production checklist

This project is a complete, working foundation. Before treating real patients, add the following:

- **Database:** move from SQLite to PostgreSQL (Supabase, Neon or RDS). `core/db.py` is the only file that talks to the database.
- **Payments:** replace the demo checkout in `core/appointments.py → book()` with Razorpay, Stripe or PayU, and confirm bookings from payment webhooks.
- **Video:** public `meet.jit.si` limits embedded calls (5 minutes and moderator sign-in). For production, use a self-hosted Jitsi, Jitsi-as-a-Service (8x8), Daily, Twilio or Agora, and set `VIDEO_BASE_URL`.
- **File storage:** move uploaded records to encrypted object storage (S3 or GCS) with signed URLs.
- **Auth:** add OTP/email verification and password reset. Streamlit's built-in `st.login` (OIDC) also supports Google and Microsoft sign-in.
- **Compliance (India):** Telemedicine Practice Guidelines 2020 (doctor registration display, consent, record keeping), the Digital Personal Data Protection Act 2023, and ABDM/ABHA integration if needed. Elsewhere, check HIPAA (US) or GDPR (EU).
- **Notifications:** connect email or SMS (SendGrid, Twilio, MSG91) to the `comms.notify()` function.

---

## ⚕️ Disclaimer

This software is provided for demonstration and educational purposes. The symptom checker and AI assistant give general guidance, not a diagnosis. It is not a substitute for professional medical care. In an emergency, call your local emergency number (112 in India).
