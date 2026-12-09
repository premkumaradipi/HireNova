
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import apply_styles, create_account

st.set_page_config(page_title="HireNova | Sign Up", page_icon="📝", layout="centered")
apply_styles()

st.markdown('<div class="brand" style="text-align:center"><span>HN</span> HireNova</div>', unsafe_allow_html=True)

st.markdown('<div class="auth-card">', unsafe_allow_html=True)

st.markdown("## Create account")
st.markdown(
    '<p class="subtitle">Start your job search journey</p>',
    unsafe_allow_html=True
)

with st.form("signup_form"):
    username = st.text_input("Username", placeholder="Enter username")
    password = st.text_input("Password", type="password", placeholder="Create password")
    email = st.text_input("Email", placeholder="Enter email address")
    phone = st.text_input("Phone", placeholder="Enter phone number")
    address = st.text_input("Address", placeholder="Enter your address")

    submitted = st.form_submit_button(
        "Create Account",
        use_container_width=True
    )

if submitted:
    if not all([username.strip(), password, email.strip(), phone.strip(), address.strip()]):
        st.error("Please fill in all fields.")
    else:
        try:
            success, message = create_account(
                username.strip(),
                password,
                email.strip(),
                phone.strip(),
                address.strip()
            )

            if success:
                st.success(message)
                st.info("Your account is ready. Please sign in.")
            else:
                st.error(message)

        except Exception:
            st.error("Unable to create account. Please check your details and database.")

st.markdown("</div>", unsafe_allow_html=True)

st.write("")

if st.button("Already have an account? Sign In", use_container_width=True):
    st.switch_page("pages/2_SignIn.py")

if st.button("← Back to Home", use_container_width=True):
    st.switch_page("pages/1_Landing.py")
