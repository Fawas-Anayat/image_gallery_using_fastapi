# app.py - Complete Streamlit Frontend for Image Gallery

import streamlit as st
import requests
from PIL import Image
import io

# ==================== CONFIGURATION ====================
API_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="Image Gallery",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    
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
    
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        color: #155724;
        margin: 1rem 0;
    }
    
    .error-box {
        padding: 1rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        color: #721c24;
        margin: 1rem 0;
    }
    
    .info-box {
        padding: 1rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        color: #0c5460;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== SESSION STATE ====================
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


# ==================== SIGNUP PAGE ====================
def signup_page():
    """User registration page"""
    
    st.markdown("<h1>🖼️ Image Gallery - Sign Up</h1>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Create Your Account")
        st.markdown("---")
        
        with st.form("signup_form", clear_on_submit=True):
            username = st.text_input(
                "👤 Username",
                placeholder="Enter username (min 3 characters)"
            )
            
            email = st.text_input(
                "📧 Email",
                placeholder="your.email@example.com"
            )
            
            password = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Enter password (min 6 characters)"
            )
            
            confirm_password = st.text_input(
                "🔒 Confirm Password",
                type="password",
                placeholder="Confirm your password"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            submit = st.form_submit_button("🚀 Create Account", use_container_width=True)
            
            if submit:
                # Validation
                if not username or not email or not password:
                    st.error("⚠️ All fields are required!")
                elif len(username) < 3:
                    st.error("⚠️ Username must be at least 3 characters!")
                elif len(password) < 6:
                    st.error("⚠️ Password must be at least 6 characters!")
                elif password != confirm_password:
                    st.error("⚠️ Passwords do not match!")
                elif "@" not in email:
                    st.error("⚠️ Please enter a valid email!")
                else:
                    # Call API
                    data = {
                        "username": username,
                        "email": email,
                        "password": password
                    }
                    
                    try:
                        with st.spinner("Creating your account..."):
                            response = requests.post(f"{API_URL}/signup", json=data)
                        
                        if response.status_code == 200:
                            st.success("✅ Account created successfully! Please login.")
                            st.balloons()
                            st.session_state.page = 'login'
                            st.rerun()
                        else:
                            error = response.json().get("detail", "Signup failed")
                            st.error(f"❌ {error}")
                    except Exception as e:
                        st.error(f"❌ Connection error: {str(e)}")
        
        st.markdown("---")
        if st.button("Already have an account? 👉 Login", use_container_width=True):
            st.session_state.page = 'login'
            st.rerun()


# ==================== LOGIN PAGE ====================
def login_page():
    """User login page"""
    
    st.markdown("<h1>🖼️ Image Gallery - Login</h1>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Welcome Back!")
        st.markdown("---")
        
        with st.form("login_form", clear_on_submit=True):
            username = st.text_input(
                "👤 Username",
                placeholder="Enter your username"
            )
            
            password = st.text_input(
                "🔒 Password",
                type="password",
                placeholder="Enter your password"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            submit = st.form_submit_button("🔓 Login", use_container_width=True)
            
            if submit:
                if not username or not password:
                    st.error("⚠️ Please enter both username and password!")
                else:
                    # Call API
                    data = {
                        "username": username,
                        "password": password
                    }
                    
                    try:
                        with st.spinner("Logging in..."):
                            response = requests.post(f"{API_URL}/login", json=data)
                        
                        if response.status_code == 200:
                            result = response.json()
                            
                            # Store token and username
                            st.session_state.token = result.get("access token")
                            st.session_state.username = username
                            st.session_state.page = 'gallery'
                            
                            st.success("✅ Login successful!")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("❌ Invalid username or password!")
                    except Exception as e:
                        st.error(f"❌ Connection error: {str(e)}")
        
        st.markdown("---")
        if st.button("Create Account 📝", use_container_width=True):
            st.session_state.page = 'signup'
            st.rerun()


# ==================== GALLERY PAGE ====================
def gallery_page():
    """Main gallery page with upload and view images"""
    
    st.markdown(f"<h1>🖼️ Welcome, {st.session_state.username}!</h1>", unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 📋 Menu")
        st.markdown("---")
        
        if st.button("📤 Upload Image", use_container_width=True):
            st.session_state.view = 'upload'
            st.rerun()
        
        if st.button("🖼️ My Gallery", use_container_width=True):
            st.session_state.view = 'gallery'
            st.rerun()
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.token = None
            st.session_state.username = None
            st.session_state.page = 'login'
            st.success("Logged out successfully!")
            st.rerun()
    
    # Show appropriate view
    if st.session_state.view == 'upload':
        upload_section()
    else:
        view_images_section()


# ==================== UPLOAD SECTION ====================
def upload_section():
    """Image upload interface"""
    
    st.markdown("### 📤 Upload Your Image")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=['jpg', 'jpeg', 'png', 'gif', 'webp'],
            help="Maximum file size: 5MB"
        )
        
        if uploaded_file is not None:
            st.markdown("#### 👁️ Preview")
            try:
                image = Image.open(uploaded_file)
                st.image(image, use_container_width=True, caption=f"Preview: {uploaded_file.name}")
                
                file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Filename", uploaded_file.name)
                with col_b:
                    st.metric("Size", f"{file_size_mb:.2f} MB")
                
                st.markdown("---")
                
            except Exception as e:
                st.error(f"❌ Error loading image: {str(e)}")
    
    with col2:
        if uploaded_file is not None:
            st.markdown("#### 🎯 Actions")
            
            if st.button("📤 Upload", use_container_width=True, type="primary"):
                uploaded_file.seek(0)
                
                # Prepare files for upload
                files = {
                    "file_in": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
                }
                
                try:
                    with st.spinner("Uploading..."):
                        response = requests.post(
                            f"{API_URL}/upload?user_id={st.session_state.user_id}",
                            files=files
                        )
                    
                    if response.status_code == 200:
                        st.success("✅ Image uploaded successfully!")
                        st.balloons()
                        
                        if st.button("👀 View Gallery", use_container_width=True):
                            st.session_state.view = 'gallery'
                            st.rerun()
                    else:
                        error = response.json().get("detail", "Upload failed")
                        st.error(f"❌ {error}")
                
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
            
            if st.button("🗑️ Clear", use_container_width=True):
                st.rerun()
        else:
            st.info("👆 Upload an image to get started")


# ==================== VIEW IMAGES SECTION ====================
def view_images_section():
    """Display all user's images in a grid"""
    
    st.markdown("### 🖼️ My Gallery")
    st.markdown("---")
    
    try:
        # Fetch image list (JSON)
        with st.spinner("Loading your images..."):
            response = requests.get(
                f"{API_URL}/my_all_images?user_id={st.session_state.user_id}",
                timeout=10
            )
        
        if response.status_code == 200:
            data = response.json()
            total = data.get("total", 0)
            images = data.get("images", [])
            
            if total == 0:
                st.info("📭 No images found yet!")
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    if st.button("📤 Upload Your First Image", use_container_width=True, type="primary"):
                        st.session_state.view = 'upload'
                        st.rerun()
                return
            
            st.success(f"✅ Found {total} image{'s' if total > 1 else ''}!")
            st.markdown("---")
            
            # Display images in 3-column grid
            cols = st.columns(3)
            
            for idx, img_data in enumerate(images):
                col_idx = idx % 3
                
                with cols[col_idx]:
                    try:
                        # Fetch the actual image file
                        img_response = requests.get(
                            f"{API_URL}/images/{img_data['id']}?user_id={st.session_state.user_id}",
                            timeout=10
                        )
                        
                        if img_response.status_code == 200:
                            # Get bytes from response
                            image_bytes = img_response.content
                            
                            # Create PIL Image
                            image = Image.open(io.BytesIO(image_bytes))
                            
                            # Display image
                            st.image(image, use_container_width=True)
                            
                            # Image info
                            st.caption(f"**{img_data['original_filename']}**")
                            st.caption(f"📏 {img_data['file_size_mb']} MB")
                            st.caption(f"📅 {img_data['upload_date']}")
                            
                            # Download and Delete buttons
                            col_a, col_b = st.columns(2)
                            
                            with col_a:
                                st.download_button(
                                    label="💾",
                                    data=image_bytes,
                                    file_name=img_data['original_filename'],
                                    mime="image/jpeg",
                                    key=f"download_{img_data['id']}",
                                    use_container_width=True
                                )
                            
                            with col_b:
                                if st.button("🗑️", key=f"delete_{img_data['id']}", use_container_width=True):
                                    delete_response = requests.delete(
                                        f"{API_URL}/images/{img_data['id']}?user_id={st.session_state.user_id}"
                                    )
                                    
                                    if delete_response.status_code == 200:
                                        st.success("✅ Deleted!")
                                        st.rerun()
                                    else:
                                        st.error("❌ Delete failed")
                        else:
                            st.error(f"Failed to load image (Status: {img_response.status_code})")
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                    
                    st.markdown("---")
        
        elif response.status_code == 404:
            st.info("📭 No images found!")
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("📤 Upload First Image", use_container_width=True, type="primary"):
                    st.session_state.view = 'upload'
                    st.rerun()
        else:
            st.error(f"❌ Failed to load gallery (Status: {response.status_code})")
    
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Is FastAPI running?")
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")


# ==================== MAIN APP ====================
def main():
    """Main application logic"""
    
    # Check API connection on startup
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        if response.status_code != 200:
            st.error("⚠️ API server is not responding correctly")
    except:
        st.error("⚠️ Cannot connect to API. Start FastAPI with: `uvicorn main:app --reload`")
        st.stop()
    
    # Route to appropriate page
    if st.session_state.token:
        gallery_page()
    elif st.session_state.page == 'signup':
        signup_page()
    else:
        login_page()


if __name__ == "__main__":
    main()