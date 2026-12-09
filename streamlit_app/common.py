
import os
import sys
from pathlib import Path

import django
import streamlit as st

# Connect to existing Django project
ROOT = Path(__file__).resolve().parents[1]
DJANGO_PROJECT = ROOT / "HireNovaConnect"

sys.path.insert(0, str(DJANGO_PROJECT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "HireNovaConnect.settings")

from django.apps import apps

if not apps.ready:
    django.setup()

from django.contrib.sessions.backends.db import SessionStore
from django.urls import reverse
from delivery.models import User


def create_django_login_url(customer):
    handoff_session = SessionStore()
    handoff_session["_streamlit_handoff_username"] = customer.username
    handoff_session.set_expiry(60)
    handoff_session.save()

    session_key = handoff_session.session_key
    if not session_key:
        raise RuntimeError("Django did not create a login handoff session.")

    django_base_url = os.environ.get(
        "DJANGO_BASE_URL",
        "http://127.0.0.1:8000",
    ).rstrip("/")
    handoff_path = reverse(
        "streamlit_login_handoff",
        kwargs={"session_key": session_key},
    )
    return f"{django_base_url}{handoff_path}"


def apply_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    .stApp {
        background: linear-gradient(135deg, #f5f7ff, #edf3ff);
        font-family: 'Inter', sans-serif;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebarNav"] {
        display: none;
    }

    .block-container {
        padding-top: 2rem;
        max-width: 1100px;
    }

    .brand {
        font-size: 27px;
        font-weight: 800;
        color: #263b80;
        letter-spacing: -1px;
    }

    .brand span {
        background: #405de6;
        color: white;
        padding: 8px 11px;
        border-radius: 10px;
        margin-right: 9px;
    }

    .hero {
        padding: 65px 35px;
        background: linear-gradient(120deg, #253b83, #526de8);
        color: white;
        border-radius: 22px;
        margin-top: 30px;
    }

    .hero h1 {
        font-size: 43px;
        line-height: 1.2;
        font-weight: 800;
    }

    .hero p {
        font-size: 16px;
        color: #e5eaff;
        line-height: 1.8;
    }

    .auth-card {
        background: white;
        padding: 32px;
        border-radius: 20px;
        box-shadow: 0 12px 40px rgba(39, 61, 120, 0.10);
        border: 1px solid #e5eaff;
        margin-top: 25px;
    }

    h1, h2, h3 {
        color: #24366f;
    }

    label {
        color: #34446d !important;
        font-weight: 600 !important;
    }

    .stTextInput input {
        border-radius: 9px;
        border: 1px solid #d8def0;
        padding: 12px;
    }

    .stButton button, .stFormSubmitButton button {
        background: #405de6;
        color: white;
        border: none;
        border-radius: 9px;
        font-weight: 600;
        min-height: 43px;
    }

    .stButton button:hover, .stFormSubmitButton button:hover {
        background: #293fae;
        color: white;
        border: none;
    }

    .subtitle {
        color: #75809d;
        font-size: 15px;
    }

    .footer {
        text-align: center;
        color: #8290ad;
        margin-top: 45px;
        font-size: 13px;
    }
    </style>
    """, unsafe_allow_html=True)


def create_account(username, password, email, phone, address):
    if User.objects.filter(username=username).exists():
        return False, "Username already exists."

    customer = User(
        username=username,
        email=email,
        phone=phone,
        address=address
    )
    customer.set_password(password)
    customer.save()

    return True, "Account created successfully!"


def authenticate_user(username, password):
    customer = User.objects.filter(username=username).first()
    if customer and customer.check_password(password):
        return customer

    return None
