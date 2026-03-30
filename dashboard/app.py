"""Streamlit Dashboard for AgriHelper"""
import streamlit as st
import pandas as pd
import requests
import sqlite3
import base64
from datetime import datetime
import os
from pathlib import Path
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# API configuration
API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = os.getenv("API_PORT", "8000")

# .env uses API_HOST=0.0.0.0 for binding, but browsers cannot call 0.0.0.0.
if API_HOST in ("0.0.0.0", "::", ""):
    API_HOST = "localhost"

API_BASE_URL = f"http://{API_HOST}:{API_PORT}/api"
REQUEST_TIMEOUT = 8  # Increased timeout for stability

st.set_page_config(
    page_title="AgriHelper",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="expanded",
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

    /* Hide Streamlit default branding/footer (keep top rerun/deploy controls visible) */
    footer { visibility: hidden; }
    /* Reduce extra top whitespace inside the app body */
    .block-container { padding-top: 0rem !important; }
    h1, h2, h3 { margin-top: 0.2rem !important; }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state for stability
if "backend_connected" not in st.session_state:
    st.session_state.backend_connected = False
if "connection_error" not in st.session_state:
    st.session_state.connection_error = None
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "email_saved" not in st.session_state:
    st.session_state.email_saved = False

ALLOWED_LOGIN_EMAIL = "agrihelper@gmail.com"
PAGE_OPTIONS = ["Dashboard", "Manage Farmers", "Send Messages", "Analytics", "Settings"]


def _get_query_params() -> dict:
    return st.experimental_get_query_params()


def _set_query_params(**kwargs):
    st.experimental_set_query_params(**kwargs)


def _restore_auth_and_page_from_url():
    """Keep login and selected page across browser refresh."""
    params = _get_query_params()
    login_flag = params.get("login", ["0"])[0]
    email = params.get("email", [""])[0].lower()
    page = params.get("page", [""])[0]

    if login_flag == "1" and email == ALLOWED_LOGIN_EMAIL:
        st.session_state.email_saved = True
    if page in PAGE_OPTIONS:
        st.session_state.page = page


def _persist_auth_and_page_to_url():
    if st.session_state.email_saved:
        _set_query_params(login="1", email=ALLOWED_LOGIN_EMAIL, page=st.session_state.page)
    else:
        _set_query_params(login="0", page="Dashboard")


def _get_sqlite_db_path() -> str:
    """
    Resolve sqlite file path from DATABASE_URL.
    Expected format in this project: sqlite:///./agrihelper.db
    """
    database_url = os.getenv("DATABASE_URL", "sqlite:///./agrihelper.db")
    if database_url.startswith("sqlite:///"):
        return database_url.replace("sqlite:///", "", 1)
    return "agrihelper.db"


def _ensure_dashboard_tables() -> None:
    """Create small dashboard-only tables (no backend schema changes)."""
    db_path = _get_sqlite_db_path()
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS dashboard_emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _save_email(email: str) -> None:
    db_path = _get_sqlite_db_path()
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "INSERT OR IGNORE INTO dashboard_emails (email) VALUES (?)",
            (email,),
        )
        conn.commit()
    finally:
        conn.close()


_ensure_dashboard_tables()

def _login_blocking():
    """Styled email-only login gate."""
    st.markdown(
        """
        <style>
            #MainMenu { visibility: hidden; }

            div[data-testid="stForm"] {
                width: 100% !important;
                max-width: none !important;
                margin: 8vh auto 0 auto;
                padding: 56px 56px 40px 56px;
                background: rgba(8, 8, 8, 0.92);
                border: 1px solid rgba(255, 255, 255, 0.30);
                border-radius: 18px;
                box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
            }
            .login-typing-wrap {
                text-align: center;
                margin-bottom: 20px;
            }
            .login-typing {
                font-size: 42px;
                font-weight: 700;
                line-height: 1.1;
                display: inline-block;
                color: #ffffff;
            }
            .login-typing::after {
                content: "LOGIN";
                display: inline-block;
                white-space: nowrap;
                overflow: hidden;
                width: 0ch;
                border-right: 2px solid #ffffff;
                animation:
                    switchWord 20s infinite,
                    typeErase 10s steps(10, end) infinite,
                    caretBlink 1.4s step-end infinite;
            }
            @keyframes switchWord {
                0%, 49.999% { content: "LOGIN"; }
                50%, 100% { content: "AgriHelper"; }
            }
            @keyframes typeErase {
                0% { width: 0ch; }
                22% { width: 10ch; }
                36% { width: 10ch; }
                49% { width: 0ch; }
                50% { width: 0ch; }
                72% { width: 10ch; }
                86% { width: 10ch; }
                100% { width: 0ch; }
            }
            @keyframes caretBlink {
                50% { border-color: transparent; }
            }
            div[data-testid="stForm"] .stTextInput > div > div > input {
                background: rgba(255,255,255,0.05);
                border: 1px solid rgba(255,255,255,0.28);
                border-radius: 8px;
                min-height: 52px;
                font-size: 20px;
            }
            div[data-testid="stForm"] .stTextInput > label {
                font-weight: 600;
                font-size: 20px;
            }
            div[data-testid="stForm"] .stButton > button {
                border-radius: 999px;
                font-weight: 700;
                min-height: 58px;
                font-size: 22px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    _, center, _ = st.columns([1.2, 1.8, 1.2])
    with center:
        with st.form("login_form", clear_on_submit=False):
            st.markdown('<div class="login-typing-wrap"><span class="login-typing"></span></div>', unsafe_allow_html=True)
            email = st.text_input("Email", placeholder="credentials", key="login_email_input")
            login_clicked = st.form_submit_button("Log in", use_container_width=True)

            if login_clicked:
                if email.strip().lower() == ALLOWED_LOGIN_EMAIL:
                    _save_email(email.strip().lower())
                    st.session_state.email_saved = True
                    _persist_auth_and_page_to_url()
                    st.rerun()
                else:
                    st.error("Access denied. Use the authorized AgriHelper login email.")


_restore_auth_and_page_from_url()

if not st.session_state.email_saved:
    _login_blocking()
    st.stop()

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


def get_message_rows() -> list[dict]:
    """Read message rows directly from SQLite for analytics."""
    db_path = _get_sqlite_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT id, farmer_id, phone_number, message_type, content, response, created_at
            FROM messages
            ORDER BY created_at DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()


def _intent_from_text(text: str) -> str:
    message = (text or "").lower()
    if any(word in message for word in ["weather", "rain", "temperature", "wind", "storm"]):
        return "Weather"
    if any(word in message for word in ["pest", "insect", "bug", "disease", "leaf"]):
        return "Pest Control"
    if any(word in message for word in ["fertilizer", "manure", "compost", "soil", "nutrients"]):
        return "Fertilizer"
    if any(word in message for word in ["water", "irrigation", "drought", "yield", "harvest", "grow", "crop"]):
        return "Crop Advice"
    return "Other"


def _region_from_location(location: str) -> str:
    if not location:
        return "Unknown"
    # Keep region simple and human-readable.
    return location.split(",")[0].strip() or "Unknown"


def render_paginated_table(df: pd.DataFrame, key_prefix: str, page_size: int = 10):
    """Render any dataframe with 10-row pagination controls."""
    if df.empty:
        st.info("No data available.")
        return

    total_rows = len(df)
    total_pages = max(1, (total_rows + page_size - 1) // page_size)
    page_key = f"{key_prefix}_page"
    if page_key not in st.session_state:
        st.session_state[page_key] = 1

    start = (st.session_state[page_key] - 1) * page_size
    end = start + page_size
    st.dataframe(df.iloc[start:end], use_container_width=True)

    col1, col2, col3 = st.columns([2, 2, 4])
    with col1:
        if st.button("Previous", key=f"{key_prefix}_prev", disabled=st.session_state[page_key] <= 1):
            st.session_state[page_key] -= 1
    with col2:
        if st.button("Next", key=f"{key_prefix}_next", disabled=st.session_state[page_key] >= total_pages):
            st.session_state[page_key] += 1
    with col3:
        st.caption(f"Page {st.session_state[page_key]} of {total_pages} | {total_rows} total rows")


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


assets_dir = Path(__file__).resolve().parent / "assets"

def _svg_to_data_uri(svg_path: Path) -> str:
    svg_text = svg_path.read_text(encoding="utf-8")
    svg_b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{svg_b64}"

def _nav_icon(name: str) -> str:
    path = assets_dir / f"{name}.svg"
    if not path.exists():
        # Fallback: empty string if icon not present
        return ""
    return _svg_to_data_uri(path)

_ICONS = {
    "Dashboard": _nav_icon("dashboard"),
    "Manage Farmers": _nav_icon("farmers"),
    "Send Messages": _nav_icon("messages"),
    "Analytics": _nav_icon("analytics"),
    "Settings": _nav_icon("settings"),
}

page_options = PAGE_OPTIONS
current_index = page_options.index(st.session_state.page) if st.session_state.page in page_options else 0

with st.sidebar:
    st.markdown(
        """
        <style>
            section[data-testid="stSidebar"] { width: 255px !important; }

            /* Hide the radio circles (checkbox-like UI) but keep clickable labels */
            div[role="radiogroup"] input { display: none !important; }
            /* Streamlit radio uses an extra div for the selection indicator; hide it */
            div[role="radiogroup"] label > div:first-child { display: none !important; }

            /* Layout + spacing for nav items */
            div[role="radiogroup"] label {
                display: flex;
                align-items: center;
                gap: 10px;
                padding: 10px 10px;
                border-radius: 12px;
                margin: 2px 0;
            }

            /* Hover highlight */
            div[role="radiogroup"] label:hover {
                background: rgba(43, 122, 120, 0.12);
            }

            /* Selected highlight */
            div[role="radiogroup"] label:has(input:checked) {
                background: rgba(43, 122, 120, 0.18);
                border: 1px solid rgba(43, 122, 120, 0.35);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    css_icon_rules = f"""
        div[role="radiogroup"] label::before {{
            content: "";
            width: 22px;
            height: 22px;
            display: inline-block;
            background-repeat: no-repeat;
            background-position: center;
            background-size: contain;
        }}
        div[role="radiogroup"] label:nth-of-type(1)::before {{ background-image: url('{_ICONS["Dashboard"]}'); }}
        div[role="radiogroup"] label:nth-of-type(2)::before {{ background-image: url('{_ICONS["Manage Farmers"]}'); }}
        div[role="radiogroup"] label:nth-of-type(3)::before {{ background-image: url('{_ICONS["Send Messages"]}'); }}
        div[role="radiogroup"] label:nth-of-type(4)::before {{ background-image: url('{_ICONS["Analytics"]}'); }}
        div[role="radiogroup"] label:nth-of-type(5)::before {{ background-image: url('{_ICONS["Settings"]}'); }}
    """
    st.markdown(f"<style>{css_icon_rules}</style>", unsafe_allow_html=True)

    # Header
    st.title("AgriHelper Dashboard")

    # Connection status
    connected = check_backend_connection()
    if connected:
        st.success("Backend connected")
    else:
        st.error("Backend offline")

    st.markdown("---")

    selected = st.radio(
        "Menu",
        page_options,
        index=current_index,
        key="nav_radio",
        label_visibility="visible",
    )

    st.session_state.page = selected

page = st.session_state.page
_persist_auth_and_page_to_url()

# Main Content
if page == "Dashboard":
    st.title("Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    farmers = get_farmers()
    message_rows = get_message_rows()
    active_farmers = len([f for f in farmers if f.get("is_active", True)])
    outgoing_today = 0
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    for msg in message_rows:
        created_at = str(msg.get("created_at", ""))
        if msg.get("message_type") == "outgoing" and today_str in created_at:
            outgoing_today += 1
    
    with col1:
        st.metric("Total Farmers", len(farmers), delta="Active: " + str(active_farmers))
    
    with col2:
        st.metric("Messages Today", str(outgoing_today), delta="Outgoing SMS")
    
    with col3:
        st.metric("Alerts Sent", str(outgoing_today), delta="Total sends today")
    
    with col4:
        st.metric("System Status", "Online", delta="All services running")
    
    st.markdown("---")
    
    # Recent Activity
    st.subheader("Recent Farmers")
    if farmers:
        df = pd.DataFrame(farmers)
        view_df = df[["id", "phone_number", "name", "location", "crops"]]
        render_paginated_table(view_df, key_prefix="recent_farmers", page_size=10)
    else:
        st.info("No farmers registered yet. Use 'Manage Farmers' to add some!")


elif page == "Manage Farmers":
    st.title("Farmers")
    
    tab1, tab2 = st.tabs(["Add New Farmer", "View All Farmers"])
    
    with tab1:
        st.subheader("Add farmer")
        with st.form("add_farmer_form"):
            phone_number = st.text_input("Phone number", placeholder="+263712345678")
            name = st.text_input("Farmer name", placeholder="Wadzanai Maedzesera")
            location = st.text_input("Location (village/district)", placeholder="Harare, Zimbabwe")
            crops = st.text_input("Crops (comma-separated)", placeholder="Maize, Tomato, Onion")
            
            col1, col2 = st.columns(2)
            with col1:
                language = st.selectbox("Preferred language", ["en", "sn", "nd"], format_func=lambda x: {"en": "English", "sn": "Shona", "nd": "Ndebele"}[x])
            
            if st.form_submit_button("Register farmer"):
                if phone_number and name and location and crops:
                    result = create_farmer(phone_number, name, location, crops, language)
                    if result and "error" not in result:
                        st.success(f"Farmer registered (ID: {result.get('id')}).")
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
            render_paginated_table(df, key_prefix="all_farmers", page_size=10)
            st.info(f"Total: {len(farmers)} farmers registered")
        else:
            st.info("No farmers registered yet")


elif page == "Send Messages":
    st.title("Messaging")
    
    farmers = get_farmers()
    
    if farmers:
        # Farmer filter controls
        filter_col1, filter_col2 = st.columns([1, 2])
        with filter_col1:
            filter_by = st.selectbox("Filter by", ["ID", "Name", "Email", "Location"])
        with filter_col2:
            filter_term = st.text_input("Search farmer", placeholder="Type to filter...", key="messaging_farmer_filter")

        search_applied = bool(filter_term.strip())
        filtered_farmers = list(farmers)
        if search_applied:
            q = filter_term.strip().lower()
            if filter_by == "ID":
                filtered_farmers = [f for f in farmers if q in str(f.get("id", "")).lower()]
            elif filter_by == "Name":
                filtered_farmers = [f for f in farmers if q in str(f.get("name", "")).lower()]
            elif filter_by == "Email":
                # Email is optional and may not be present in existing schema/records.
                filtered_farmers = [f for f in farmers if q in str(f.get("email", "")).lower()]
            elif filter_by == "Location":
                filtered_farmers = [f for f in farmers if q in str(f.get("location", "")).lower()]

        if search_applied and not filtered_farmers:
            st.warning("No farmer matches your filter. Clear search to see all farmers.")
            filtered_farmers = []

        farmer_options = {f["phone_number"]: f.get("name", f["phone_number"]) for f in filtered_farmers}
        farmer_languages = {f["phone_number"]: f.get("language", "en") for f in filtered_farmers}
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            phone_options = list(farmer_options.keys())
            if phone_options:
                selected_phone = st.selectbox(
                    "Select Farmer",
                    options=phone_options,
                    format_func=lambda x: f"{farmer_options[x]} ({x})"
                )
            else:
                selected_phone = None
                st.selectbox("Select Farmer", options=[], disabled=True)
        
        with col2:
            broadcast = st.checkbox("Send to all Farmers")
        
        message = st.text_area("Message", height=100, placeholder="Type your message in English...")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write("Message language")
            language = st.radio(
                "Language",
                ["auto", "en", "sn", "nd"],
                format_func=lambda x: {
                    "auto": "Auto (Farmer preference)",
                    "en": "English",
                    "sn": "Shona",
                    "nd": "Ndebele"
                }[x],
                horizontal=False
            )
        
        if selected_phone is None and not broadcast:
            st.info("No farmer available for the current filter.")
        elif broadcast:
            st.info(f"Will send to all {len(farmer_options)} farmers in their preferred languages.")
        else:
            farmer_lang = farmer_languages.get(selected_phone, "en")
            lang_name = {"en": "English", "sn": "Shona", "nd": "Ndebele"}.get(farmer_lang, farmer_lang)
            st.info(f"Farmer language preference: {lang_name}")
        
        if st.button("Send message", use_container_width=True):
            if message.strip():
                if broadcast:
                    success_count = 0
                    for phone in farmer_options.keys():
                        farmer_lang = farmer_languages.get(phone, "en")
                        result = send_sms(phone, message, farmer_lang)
                        if result:
                            success_count += 1
                            st.success(f"Sent to {farmer_options[phone]}")
                    st.info(f"Broadcast complete: {success_count}/{len(farmer_options)} messages sent.")
                else:
                    if selected_phone is None:
                        st.warning("No farmer selected. Clear or change your filter.")
                        st.stop()
                    result = send_sms(selected_phone, message, language)
                    if result:
                        st.success(f"Message sent to {farmer_options[selected_phone]}.")
                    else:
                        st.error("Failed to send message")
            else:
                st.warning("Please enter a message")
    else:
        st.info("No farmers registered. Add one in 'Manage Farmers'.")


elif page == "Analytics":
    st.title("Analytics")
    
    farmers = get_farmers()
    message_rows = get_message_rows()

    # Build message intents from logged message content
    intent_counts = {}
    for msg in message_rows:
        if msg.get("message_type") != "incoming":
            continue
        intent = _intent_from_text(msg.get("content", ""))
        intent_counts[intent] = intent_counts.get(intent, 0) + 1
    if not intent_counts:
        intent_counts = {"No data": 0}

    # Build region counts from farmer locations
    region_counts = {}
    for farmer in farmers:
        if not farmer.get("is_active", True):
            continue
        region = _region_from_location(farmer.get("location", ""))
        region_counts[region] = region_counts.get(region, 0) + 1
    if not region_counts:
        region_counts = {"No data": 0}

    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Messages by Intent")
        data = pd.DataFrame({"Intent": list(intent_counts.keys()), "Count": list(intent_counts.values())})
        st.bar_chart(data.set_index("Intent"))
    
    with col2:
        st.subheader("Active Farmers by Region")
        data = pd.DataFrame({"Region": list(region_counts.keys()), "Farmers": list(region_counts.values())})
        st.bar_chart(data.set_index("Region")["Farmers"])
    
    st.markdown("---")
    st.info("More detailed analytics coming soon!")


elif page == "Settings":
    st.title("Settings")
    
    tab1, tab2, tab3 = st.tabs(["Configuration", "Languages", "Translation tool"])
    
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
        AgriHelper provides farming advice in 3 languages:
        - English (en): International language
        - Shona (sn): ChiShona (Zimbabwe, Botswana)
        - Ndebele (nd): isiNdebele (Zimbabwe, South Africa)
        
        How it works:
        1. Each farmer can select their preferred language when registering
        2. When you send SMS, it is sent in the farmer's preferred language
        3. Incoming messages are translated to English for processing
        4. AI advice is generated in the farmer's native language
        """)
        
        st.info("""
        Smart language features:
        - Detect farmer language from incoming SMS
        - Automatically translate messages when needed
        - Generate advice in the farmer's language
        - Send broadcasts to all farmers
        """)
    
    with tab3:
        st.subheader("Translation tool")
        st.write("Translate a message:")
        
        source_lang = st.selectbox(
            "From",
            ["en", "sn", "nd"],
            format_func=lambda x: {"en": "English", "sn": "Shona", "nd": "Ndebele"}[x]
        )
        
        target_lang = st.selectbox(
            "To",
            ["en", "sn", "nd"],
            format_func=lambda x: {"en": "English", "sn": "Shona", "nd": "Ndebele"}[x]
        )
        
        test_message = st.text_area("Message to translate:", placeholder="Enter a message...")
        
        if st.button("Translate", use_container_width=True):
            if test_message.strip():
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/sms/translate",
                        json={
                            "message": test_message,
                            "source_language": source_lang,
                            "target_language": target_lang,
                        },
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
    
    st.subheader("About")
    st.markdown("""
    **AgriHelper SMS** - Farming Advisory at your fingertips
    
    - Real-time farming advice
    - SMS-based communication
    - AI-powered chatbot
    - Weather integration
    - Farm management dashboard
    
    Version: 1.0.0
    """)
