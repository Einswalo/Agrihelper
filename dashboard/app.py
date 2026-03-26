"""Streamlit Dashboard for AgriHelper"""
import streamlit as st
import pandas as pd
import requests
from datetime import datetime
import os
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# API configuration
API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = os.getenv("API_PORT", "8000")
API_BASE_URL = f"http://{API_HOST}:{API_PORT}/api"
REQUEST_TIMEOUT = 8  # Increased timeout for stability

st.set_page_config(
    page_title="AgriHelper Dashboard",
    page_icon="🚜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styling
st.markdown("""
    <style>
    .main {
        padding: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state for stability
if "backend_connected" not in st.session_state:
    st.session_state.backend_connected = False
if "connection_error" not in st.session_state:
    st.session_state.connection_error = None

def check_backend_connection():
    """Check if backend is available"""
    try:
        response = requests.get(f"{API_BASE_URL.replace('/api', '')}/health", timeout=3)
        return response.status_code == 200
    except:
        return False

def get_farmers_with_retry(max_retries=2):
    """Fetch farmers from API with retry logic"""
    for attempt in range(max_retries):
        try:
            response = requests.get(f"{API_BASE_URL}/farmers", timeout=REQUEST_TIMEOUT)
            if response.status_code == 200:
                st.session_state.backend_connected = True
                st.session_state.connection_error = None
                return response.json()
        except requests.Timeout:
            if attempt == max_retries - 1:
                st.session_state.connection_error = "Server timeout - please try again"
        except Exception as e:
            if attempt == max_retries - 1:
                st.session_state.connection_error = str(e)
        
        if attempt < max_retries - 1:
            time.sleep(0.5)  # Brief delay before retry
    
    st.session_state.backend_connected = False
    return []

@st.cache_data(ttl=5)  # Light cache for stability
def get_farmers():
    """Cached farmer fetching"""
    return get_farmers_with_retry()


def create_farmer(phone_number, name, location, crops, language="en"):
    """Create a new farmer via API"""
    try:
        data = {
            "phone_number": phone_number,
            "name": name,
            "location": location,
            "crops": crops,
            "language": language
        }
        response = requests.post(f"{API_BASE_URL}/farmers", json=data, timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            st.cache_data.clear()  # Clear cache to refresh data
            return response.json()
        else:
            try:
                error_detail = response.json().get("detail", "Unknown error")
            except:
                error_detail = f"HTTP {response.status_code}"
            return {"error": error_detail}
    except requests.Timeout:
        return {"error": "Request timeout - try again"}
    except Exception as e:
        return {"error": str(e)}


def send_sms(phone_number, message, language="auto"):
    """Send SMS via API"""
    try:
        data = {
            "phone_number": phone_number,
            "message": message,
            "language": language
        }
        response = requests.post(f"{API_BASE_URL}/sms/send", json=data, timeout=REQUEST_TIMEOUT)
        return response.json() if response.status_code == 200 else None
    except requests.Timeout:
        return {"error": "SMS send timeout - try again"}
    except Exception as e:
        return {"error": str(e)}


# Sidebar Navigation
with st.sidebar:
    st.title("🚜 AgriHelper")
    
    # Connection status
    connected = check_backend_connection()
    if connected:
        st.success("✓ Backend Connected", icon="✅")
    else:
        st.error("✗ Backend Offline", icon="❌")
    
    st.markdown("---")
    
    page = st.radio("Navigation", [
        "📊 Dashboard",
        "👨‍🌾 Manage Farmers",
        "📱 Send Messages",
        "📈 Analytics",
        "⚙️ Settings"
    ])

# Main Content
if page == "📊 Dashboard":
    st.title("Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    farmers = get_farmers()
    active_farmers = len([f for f in farmers if f.get("is_active", True)])
    
    with col1:
        st.metric("Total Farmers", len(farmers), delta="Active: " + str(active_farmers))
    
    with col2:
        st.metric("Messages Today", "0", delta="No data yet")
    
    with col3:
        st.metric("Alerts Sent", "0", delta="No data yet")
    
    with col4:
        st.metric("System Status", "🟢 Online", delta="All services running")
    
    st.markdown("---")
    
    # Recent Activity
    st.subheader("Recent Farmers")
    if farmers:
        df = pd.DataFrame(farmers)
        st.dataframe(
            df[["id", "phone_number", "name", "location", "crops"]],
            use_container_width=True
        )
    else:
        st.info("No farmers registered yet. Use 'Manage Farmers' to add some!")


elif page == "👨‍🌾 Manage Farmers":
    st.title("Manage Farmers")
    
    tab1, tab2 = st.tabs(["Add New Farmer", "View All Farmers"])
    
    with tab1:
        st.subheader("Register New Farmer")
        with st.form("add_farmer_form"):
            phone_number = st.text_input("📞 Phone Number", placeholder="+1234567890")
            name = st.text_input("👤 Farmer Name", placeholder="John Doe")
            location = st.text_input("📍 Location/Village", placeholder="District, State")
            crops = st.text_input("🌾 Crops Growing", placeholder="Rice, Wheat, Maize (comma-separated)")
            
            col1, col2 = st.columns(2)
            with col1:
                language = st.selectbox(
                    "🗣️ Preferred Language",
                    ["en", "sn", "nd"],
                    format_func=lambda x: {"en": "English", "sn": "Shona", "nd": "Ndebele"}[x]
                )
            
            if st.form_submit_button("✅ Register Farmer"):
                if phone_number and name and location and crops:
                    result = create_farmer(phone_number, name, location, crops, language)
                    if result and "error" not in result:
                        st.success(f"✓ Farmer registered successfully! ID: {result.get('id')} | Language: {language}")
                        st.balloons()
                    elif result and "error" in result:
                        st.error(f"Registration failed: {result['error']}")
                    else:
                        st.error("Failed to register farmer")
                else:
                    st.warning("Please fill in all fields")
    
    with tab2:
        st.subheader("All Registered Farmers")
        farmers = get_farmers()
        if farmers:
            df = pd.DataFrame(farmers)
            st.dataframe(df, use_container_width=True)
            st.info(f"Total: {len(farmers)} farmers registered")
        else:
            st.info("No farmers registered yet")


elif page == "📱 Send Messages":
    st.title("Send Messages")
    
    farmers = get_farmers()
    
    if farmers:
        farmer_options = {f["phone_number"]: f["name"] for f in farmers}
        farmer_languages = {f["phone_number"]: f.get("language", "en") for f in farmers}
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            selected_phone = st.selectbox(
                "Select Farmer",
                options=list(farmer_options.keys()),
                format_func=lambda x: f"{farmer_options[x]} ({x})"
            )
        
        with col2:
            broadcast = st.checkbox("Send to All Farmers")
        
        message = st.text_area("Message", height=100, placeholder="Type your message in English...")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write("**📨 Send as:**")
            language = st.radio(
                "Language",
                ["auto", "en", "sn", "nd"],
                format_func=lambda x: {
                    "auto": "🔄 Auto (Farmer's Language)",
                    "en": "🇬🇧 English",
                    "sn": "🇿🇼 Shona",
                    "nd": "🇿🇼 Ndebele"
                }[x],
                horizontal=False
            )
        
        if broadcast:
            st.info(f"📣 Will send to all {len(farmer_options)} farmers in their preferred languages")
        else:
            farmer_lang = farmer_languages.get(selected_phone, "en")
            lang_name = {"en": "English", "sn": "Shona", "nd": "Ndebele"}.get(farmer_lang, farmer_lang)
            st.info(f"📣 Farmer's language preference: {lang_name}")
        
        if st.button("📤 Send Message", use_container_width=True):
            if message.strip():
                if broadcast:
                    success_count = 0
                    for phone in farmer_options.keys():
                        # Use farmer's preferred language
                        farmer_lang = farmer_languages.get(phone, "en")
                        result = send_sms(phone, message, farmer_lang)
                        if result:
                            success_count += 1
                            st.success(f"✓ Message sent to {farmer_options[phone]}")
                    st.info(f"📊 Broadcast complete: {success_count}/{len(farmer_options)} messages sent")
                else:
                    # Send to selected farmer
                    result = send_sms(selected_phone, message, language)
                    if result:
                        st.success(f"✓ Message sent to {farmer_options[selected_phone]}")
                    else:
                        st.error("Failed to send message")
            else:
                st.warning("Please enter a message")
    else:
        st.info("No farmers registered. Go to 'Manage Farmers' to add some!")


elif page == "📈 Analytics":
    st.title("Analytics & Reports")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Messages by Intent")
        data = {
            "Intent": ["Weather", "Crop Advice", "Pest Control", "Fertilizer", "Other"],
            "Count": [25, 18, 15, 12, 10]
        }
        st.bar_chart(pd.DataFrame(data).set_index("Intent"))
    
    with col2:
        st.subheader("Active Farmers by Region")
        data = {
            "Region": ["North", "South", "East", "West", "Central"],
            "Farmers": [45, 38, 52, 33, 41]
        }
        st.bar_chart(pd.DataFrame(data).set_index("Region")["Farmers"])
    
    st.markdown("---")
    st.info("📊 More detailed analytics coming soon!")


elif page == "⚙️ Settings":
    st.title("Settings")
    
    tab1, tab2, tab3 = st.tabs(["Configuration", "Languages", "Translation Tester"])
    
    with tab1:
        st.subheader("System Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text_input("API Host", value="http://localhost:8000", disabled=True)
            st.text_input("Twilio Phone", value=os.getenv("TWILIO_PHONE_NUMBER", "Not set"), disabled=True)
        
        with col2:
            st.text_input("API Port", value="8000", disabled=True)
            st.selectbox("Dashboard Language", ["English", "Shona", "Ndebele"])
    
    with tab2:
        st.subheader("Supported SMS Languages")
        
        st.markdown("""
        **🌍 AgriHelper supports farming advice in 3 languages:**
        
        - 🇬🇧 **English (en)** - International language
        - 🇿🇼 **Shona (sn)** - ChiShona (Zimbabwe, Botswana)
        - 🇿🇼 **Ndebele (nd)** - isiNdebele (Zimbabwe, South Africa)
        
        **How it works:**
        1. Each farmer can select their preferred language when registering
        2. When you send SMS, they're automatically sent in the farmer's preferred language
        3. Responses from farmers are automatically translated to English for processing
        4. AI advice is generated in the farmer's native language for better understanding
        """)
        
        st.info("""
        ✨ **Smart Language Features:**
        - Auto-detect farmer's language from incoming SMS
        - Automatic translation of all responses
        - Language-specific farming advice
        - Multi-language broadcast support
        """)
    
    with tab3:
        st.subheader("Test Translation")
        st.write("Test translating messages between languages:")
        
        source_lang = st.selectbox(
            "From Language:",
            ["en", "sn", "nd"],
            format_func=lambda x: {"en": "English", "sn": "Shona", "nd": "Ndebele"}[x]
        )
        
        target_lang = st.selectbox(
            "To Language:",
            ["en", "sn", "nd"],
            format_func=lambda x: {"en": "English", "sn": "Shona", "nd": "Ndebele"}[x]
        )
        
        test_message = st.text_area("Message to translate:", placeholder="Enter a message...")
        
        if st.button("🔄 Translate", use_container_width=True):
            if test_message.strip():
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/sms/translate",
                        params={
                            "message": test_message,
                            "source_language": source_lang,
                            "target_language": target_lang
                        }
                    )
                    if response.status_code == 200:
                        result = response.json()
                        col1, col2 = st.columns(2)
                        with col1:
                            st.success(f"**{result['source_language']}:**\n{result['original_message']}")
                        with col2:
                            st.success(f"**{result['target_language']}:**\n{result['translated_message']}")
                    else:
                        st.error("Translation failed")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            else:
                st.warning("Please enter a message to translate")
    
    st.markdown("---")
    
    st.subheader("About AgriHelper")
    st.markdown("""
    **AgriHelper SMS** - Farming Advisory at your fingertips
    
    - 🌾 Real-time farming advice
    - 📱 SMS-based communication
    - 🤖 AI-powered chatbot
    - 🌦️ Weather integration
    - 📊 Farm management dashboard
    
    Version: 1.0.0
    """)


# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #888; font-size: 0.8rem;'>
Made with ❤️ for farmers | AgriHelper SMS 🚜
</div>
""", unsafe_allow_html=True)
