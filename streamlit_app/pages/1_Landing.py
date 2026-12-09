
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import apply_styles

st.set_page_config(page_title="HireNova | Home", page_icon="💼", layout="wide")
apply_styles()

st.markdown("""
<div class="brand">
    <span>HN</span> HireNova
</div>

<div class="hero">
    <h1>Move your career forward.</h1>
    <p>
        Discover relevant opportunities, connect with employers,
        and take the next confident step in your professional journey.
    </p>
</div>
""", unsafe_allow_html=True)

st.write("")

left, right = st.columns([1, 1])

with left:
    st.markdown("### Welcome to HireNova")
    st.markdown(
        '<p class="subtitle">Your next career opportunity starts here.</p>',
        unsafe_allow_html=True
    )

with right:
    if st.button("Sign In →", use_container_width=True):
        st.switch_page("pages/2_SignIn.py")

    if st.button("Create Account →", use_container_width=True):
        st.switch_page("pages/3_SignUp.py")

st.markdown(
    '<div class="footer">© 2026 HireNova. All rights reserved.</div>',
    unsafe_allow_html=True
)
