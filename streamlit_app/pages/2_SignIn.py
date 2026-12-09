
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import apply_styles, authenticate_user, create_django_login_url

st.set_page_config(page_title="HireNova | Sign In", page_icon="🔐", layout="centered")
apply_styles()

st.markdown('<div class="brand" style="text-align:center"><span>HN</span> HireNova</div>', unsafe_allow_html=True)

st.markdown('<div class="auth-card">', unsafe_allow_html=True)

st.markdown("## Welcome back")
st.markdown(
    '<p class="subtitle">Sign in to your HireNova account</p>',
    unsafe_allow_html=True
)

with st.form("signin_form"):
    username = st.text_input("Username", placeholder="Enter your username")
    password = st.text_input("Password", type="password", placeholder="Enter your password")

    submitted = st.form_submit_button("Sign In", use_container_width=True)

if submitted:
    if not username.strip() or not password:
        st.error("Please enter your username and password.")
    else:
        customer = authenticate_user(username.strip(), password)

        if customer:
            st.session_state["username"] = customer.username
            st.session_state["role"] = (
                "admin" if customer.username.lower() == "admin"
                else "jobseeker"
            )
            st.session_state["django_login_url"] = create_django_login_url(customer)
        else:
            st.error("Invalid username or password.")

if st.session_state.get("django_login_url"):
    st.success(f"Welcome, {st.session_state['username']}!")
    st.link_button(
        "Continue to your job portal",
        st.session_state["django_login_url"],
    )

st.markdown("</div>", unsafe_allow_html=True)

st.write("")

if st.button("Create a new account", use_container_width=True):
    st.switch_page("pages/3_SignUp.py")

if st.button("← Back to Home", use_container_width=True):
    st.switch_page("pages/1_Landing.py")
