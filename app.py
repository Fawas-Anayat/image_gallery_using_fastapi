# app.py - Clean Final Version

import streamlit as st
import requests
from PIL import Image
import io

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Image Gallery",
    page_icon="🖼️",
    layout="wide"
)

st.markdown("""
    <style>
    .main { padding: 2rem; }
    h1 {
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
        border-bottom: 3px solid #1f77b4;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3rem;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

if 'token' not in st.session_state:
    st.session_state.token = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'page' not in st.session_state:
    st.session_state.page = 'login'
if 'user_id' not in st.session_state:
    st.session_state.user_id = 1
if 'view' not in st.session_state:
    st.session_state.view = 'upload'


def signup_page():
    st.markdown("<h1>🖼️ Sign Up</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Create Account")
        st.markdown("---")
        
        with st.form("signup_form"):
            username = st.text_input("Username")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")
            submit = st.form_submit_button("Create Account", use_container_width=True)
            
            if submit:
                if password != confirm:
                    st.error("Passwords don't match!")
                else:
                    try:
                        response = requests.post(f"{API_URL}/signup", json={"username": username, "email": email, "password": password})
                        if response.status_code == 200:
                            st.success("Account created!")
                            st.session_state.page = 'login'
                            st.rerun()
                        else:
                            st.error(response.json().get("detail", "Signup failed"))
                    except:
                        st.error("Connection error")
        
        if st.button("Have account? Login", use_container_width=True):
            st.session_state.page = 'login'
            st.rerun()


def login_page():
    st.markdown("<h1>🖼️ Login</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Welcome Back")
        st.markdown("---")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                try:
                    response = requests.post(f"{API_URL}/login", json={"username": username, "password": password})
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.token = result.get("access token")
                        st.session_state.username = username
                        st.session_state.page = 'gallery'
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials!")
                except:
                    st.error("Connection error")
        
        if st.button("Create Account", use_container_width=True):
            st.session_state.page = 'signup'
            st.rerun()


def gallery_page():
    st.markdown(f"<h1>🖼️ Welcome, {st.session_state.username}!</h1>", unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown("### 📋 Menu")
        st.markdown("---")
        if st.button("📤 Upload", use_container_width=True):
            st.session_state.view = 'upload'
            st.rerun()
        if st.button("🖼️ Gallery", use_container_width=True):
            st.session_state.view = 'gallery'
            st.rerun()
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.token = None
            st.session_state.page = 'login'
            st.rerun()
    
    if st.session_state.view == 'upload':
        upload_section()
    else:
        view_images_section()


def upload_section():
    st.markdown("### 📤 Upload Image")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded = st.file_uploader("Choose image", type=['jpg', 'jpeg', 'png', 'gif', 'webp'])
        if uploaded:
            image = Image.open(uploaded)
            st.image(image, width=400)
            st.metric("Size", f"{len(uploaded.getvalue()) / (1024*1024):.2f} MB")
    
    with col2:
        if uploaded:
            if st.button("📤 Upload", type="primary", use_container_width=True):
                uploaded.seek(0)
                try:
                    response = requests.post(
                        f"{API_URL}/upload?user_id={st.session_state.user_id}",
                        files={"file_in": (uploaded.name, uploaded.getvalue(), uploaded.type)}
                    )
                    if response.status_code == 200:
                        st.success("Uploaded!")
                        st.balloons()
                    else:
                        st.error("Upload failed")
                except:
                    st.error("Connection error")


def view_images_section():
    st.markdown("### 🖼️ My Gallery")
    st.markdown("---")
    
    try:
        response = requests.get(f"{API_URL}/my_all_images?user_id={st.session_state.user_id}")
        
        if response.status_code == 200:
            data = response.json()
            images = data.get("images", [])
            
            if len(images) == 0:
                st.info("No images yet!")
                return
            
            st.success(f"Found {len(images)} images")
            st.markdown("---")
            
            cols = st.columns(3)
            for idx, img in enumerate(images):
                with cols[idx % 3]:
                    try:
                        img_response = requests.get(f"{API_URL}/images/{img['id']}?user_id={st.session_state.user_id}")
                        if img_response.status_code == 200:
                            image = Image.open(io.BytesIO(img_response.content))
                            st.image(image, width=300)
                            st.caption(f"**{img['original_filename']}**")
                            st.caption(f"📏 {img['file_size_mb']} MB • 📅 {img['upload_date'][:10]}")
                            
                            col_a, col_b = st.columns(2)
                            with col_a:
                                st.download_button("💾", img_response.content, img['original_filename'], key=f"dl_{img['id']}", use_container_width=True)
                            with col_b:
                                if st.button("🗑️", key=f"del_{img['id']}", use_container_width=True):
                                    requests.delete(f"{API_URL}/images/{img['id']}?user_id={st.session_state.user_id}")
                                    st.rerun()
                    except:
                        st.error("Load error")
                    st.markdown("---")
    except:
        st.error("Connection error")


def main():
    if st.session_state.token:
        gallery_page()
    elif st.session_state.page == 'signup':
        signup_page()
    else:
        login_page()


if __name__ == "__main__":
    main()