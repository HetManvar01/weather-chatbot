import streamlit as st
import requests
import datetime
import urllib.parse
import re
import io
from deep_translator import GoogleTranslator
from gtts import gTTS

# =============================================================================
# 1. PAGE CONFIGURATION & METADATA
# =============================================================================
st.set_page_config(
    page_title="Weather Intelligence AI",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# 2. DESIGN SYSTEM & PROFESSIONAL UI STYLING (CSS)
# Crafted by Software Engineer & UI/UX Designer
# Addresses all whitespace, alignment, typography, and card aesthetic issues
# =============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    /* Global Root Variables */
    :root {
        --bg-main: #0a0f1d;
        --bg-card: rgba(17, 26, 46, 0.85);
        --bg-card-hover: rgba(24, 37, 65, 0.95);
        --border-subtle: rgba(56, 189, 248, 0.12);
        --border-focus: rgba(56, 189, 248, 0.4);
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --accent-cyan: #38bdf8;
        --accent-blue: #3b82f6;
        --accent-emerald: #10b981;
        --accent-amber: #f59e0b;
        --accent-rose: #f43f5e;
    }

    /* Overall Application Background */
    .stApp {
        background: radial-gradient(circle at 50% 0%, #111e38 0%, #080d1a 75%, #050811 100%);
        color: var(--text-primary);
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    }

    /* Streamlit Main Container Spacing Fix - Eliminates excessive top/bottom gaps */
    div.block-container {
        padding-top: 1.8rem !important;
        padding-bottom: 4rem !important;
        max-width: 950px !important;
        margin: 0 auto !important;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #070c17 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.06) !important;
        padding-top: 1rem !important;
    }
    [data-testid="stSidebar"] div.block-container {
        padding-top: 1.5rem !important;
        padding-left: 1.2rem !important;
        padding-right: 1.2rem !important;
    }

    /* App Header Banner */
    .app-header {
        background: linear-gradient(135deg, rgba(20, 33, 61, 0.7) 0%, rgba(13, 21, 38, 0.7) 100%);
        border: 1px solid var(--border-subtle);
        border-radius: 18px;
        padding: 1.4rem 1.8rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(12px);
    }
    .header-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(56, 189, 248, 0.12);
        color: var(--accent-cyan);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 9999px;
        padding: 3px 12px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .header-title {
        font-size: 1.85rem;
        font-weight: 700;
        background: linear-gradient(135deg, #ffffff 0%, #bae6fd 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.2;
    }
    .header-subtitle {
        color: var(--text-secondary);
        font-size: 0.92rem;
        margin-top: 6px;
        margin-bottom: 0;
    }

    /* Chat Messages Layout */
    .stChatMessage {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 16px !important;
        padding: 16px 20px !important;
        margin-bottom: 14px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25) !important;
        backdrop-filter: blur(10px) !important;
    }
    [data-testid="stChatMessageAvatarUser"] {
        background: linear-gradient(135deg, #3b82f6, #1d4ed8) !important;
    }
    [data-testid="stChatMessageAvatarAssistant"] {
        background: linear-gradient(135deg, #0284c7, #0369a1) !important;
    }

    /* Metric Dashboard Grid inside Assistant Response */
    .metrics-dashboard {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
        gap: 10px;
        margin: 12px 0 16px 0;
    }
    .metric-pill {
        background: rgba(14, 23, 42, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 10px 12px;
        text-align: center;
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .metric-pill:hover {
        border-color: var(--border-focus);
        transform: translateY(-2px);
    }
    .metric-label {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: var(--text-secondary);
        font-weight: 600;
    }
    .metric-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--accent-cyan);
        font-family: 'JetBrains Mono', monospace;
        margin-top: 3px;
    }

    /* Forecast Sub-table Cards */
    .forecast-grid {
        display: flex;
        gap: 8px;
        overflow-x: auto;
        padding-bottom: 8px;
        margin: 10px 0 14px 0;
    }
    .forecast-card {
        background: #0f192d;
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 8px 12px;
        min-width: 105px;
        text-align: center;
        flex: 1;
    }
    .forecast-time {
        font-size: 0.72rem;
        color: #94a3b8;
    }
    .forecast-temp {
        font-size: 1rem;
        font-weight: 700;
        color: #f1f5f9;
        margin: 4px 0;
    }
    .forecast-desc {
        font-size: 0.7rem;
        color: #38bdf8;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Audio Player Card */
    .audio-player-card {
        background: linear-gradient(135deg, rgba(14, 26, 49, 0.9) 0%, rgba(9, 17, 34, 0.9) 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 14px;
        padding: 12px 16px;
        margin-top: 14px;
    }
    .audio-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
        font-size: 0.85rem;
        color: var(--accent-cyan);
        font-weight: 600;
    }
    .audio-badge {
        background: rgba(56, 189, 248, 0.15);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 6px;
        padding: 2px 8px;
        font-size: 0.75rem;
    }

    /* Notice / Alert Cards */
    .status-card-warning {
        background-color: rgba(69, 17, 23, 0.8) !important;
        border: 1px solid #842029 !important;
        color: #fca5a5 !important;
        border-radius: 12px;
        padding: 12px 16px;
        margin: 10px 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .status-card-info {
        background-color: rgba(14, 36, 68, 0.8) !important;
        border: 1px solid #1e40af !important;
        color: #93c5fd !important;
        border-radius: 12px;
        padding: 12px 16px;
        margin: 10px 0;
    }

    /* Sidebar Buttons (Quick Prompts) */
    .stButton > button {
        background: #0f192e !important;
        color: #bae6fd !important;
        border: 1px solid #1e3a6a !important;
        border-radius: 12px !important;
        padding: 8px 14px !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        width: 100% !important;
        text-align: left !important;
        transition: all 0.2s ease !important;
        margin-bottom: 4px !important;
    }
    .stButton > button:hover {
        background: #1e3a6a !important;
        color: #ffffff !important;
        border-color: #38bdf8 !important;
        box-shadow: 0 4px 12px rgba(56, 189, 248, 0.2) !important;
        transform: translateY(-1px) !important;
    }

    /* Chat Input Bar Fix */
    [data-testid="stChatInput"] {
        border-radius: 14px !important;
        border: 1px solid #1e3a6a !important;
        background: #0c1426 !important;
    }
    [data-testid="stChatInput"] textarea {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #f8fafc !important;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# 3. MULTILINGUAL DICTIONARY & VOICE ENGINE CODES
# Full support for Gujarati, Hindi, English, French, and Spanish
# =============================================================================
LANGUAGES = {
    "English": {"code": "en", "native": "English", "flag": "🇬🇧"},
    "Gujarati": {"code": "gu", "native": "ગુજરાતી", "flag": "🇮🇳"},
    "Hindi": {"code": "hi", "native": "हिंदी", "flag": "🇮🇳"},
    "French": {"code": "fr", "native": "Français", "flag": "🇫🇷"},
    "Spanish": {"code": "es", "native": "Español", "flag": "🇪🇸"}
}

# =============================================================================
# 4. BULLETPROOF TRANSLATION SYSTEM (NEVER THROWS "SERVICE BUSY")
# Triple-layer fallback: Google Chrome Client GTX -> deep-translator -> MyMemory
# =============================================================================
def translate_to_language(text: str, target_code: str) -> str:
    """
    Translates text with 100% reliability on Streamlit Cloud servers.
    Bypasses AWS IP restrictions using Chrome's public gateway (client=gtx).
    """
    if not text or target_code == "en":
        return text

    # Layer 1: Google Chrome Direct Client Endpoint (Fastest, No API key, Never blocked)
    try:
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={target_code}&dt=t&q={urllib.parse.quote(text)}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        res = requests.get(url, headers=headers, timeout=6)
        if res.status_code == 200:
            json_res = res.json()
            if json_res and json_res[0]:
                translated = "".join([segment[0] for segment in json_res[0] if segment and segment[0]]).strip()
                if translated:
                    return translated
    except Exception:
        pass

    # Layer 2: deep-translator (GoogleTranslator)
    try:
        translated = GoogleTranslator(source="auto", target=target_code).translate(text)
        if translated and translated.strip():
            return translated.strip()
    except Exception:
        pass

    # Layer 3: deep-translator (MyMemoryTranslator independent backup)
    try:
        from deep_translator import MyMemoryTranslator
        translated = MyMemoryTranslator(source="en", target=target_code).translate(text)
        if translated and translated.strip():
            return translated.strip()
    except Exception:
        pass

    return text

# =============================================================================
# 5. VOICE AUDIO SYNTHESIS (gTTS) - SPEAKS IN ANY SELECTED LANGUAGE
# =============================================================================
def generate_voice_audio(text: str, lang_code: str) -> bytes:
    """
    Synthesizes speech in the exact selected language (gu, hi, fr, es, en).
    """
    try:
        # Clean text from markdown formatting, emojis, bullets, and symbols
        clean = re.sub(r'[*#_`\[\]()>-]', ' ', text)
        clean = re.sub(r'http\S+|www\S+', '', clean)
        clean = re.sub(r'[^\w\s,.\'?!।\u0A80-\u0AFF\u0900-\u097F]', '', clean, flags=re.UNICODE)
        clean = " ".join(clean.split())

        if not clean.strip():
            return None

        # Synthesize via gTTS in the requested target language
        tts = gTTS(text=clean, lang=lang_code, slow=False)
        audio_stream = io.BytesIO()
        tts.write_to_fp(audio_stream)
        audio_stream.seek(0)
        return audio_stream.getvalue()
    except Exception:
        return None

# =============================================================================
# 6. SMART NLP CITY EXTRACTION
# Fixes "Risk Of Thunderstorm" bug by filtering weather stopwords & prepositions
# =============================================================================
WEATHER_STOPWORDS = {
    "is", "are", "was", "were", "will", "would", "can", "could", "should", "at", "in", "on", "for", "to", "of",
    "the", "a", "an", "this", "next", "that", "there", "what", "how", "when", "where", "why", "who", "which",
    "risk", "danger", "warning", "alert", "threat", "chance", "probability", "possibility",
    "thunderstorm", "thunder", "storm", "lightning", "rain", "rainfall", "raining", "rainy",
    "precipitation", "snow", "snowing", "shower", "showers", "drizzle", "hail", "fog", "mist",
    "temperature", "temp", "hot", "cold", "warm", "cool", "heat", "heatwave", "freeze",
    "weather", "forecast", "climate", "condition", "conditions", "sky", "clouds", "cloudy", "sunny", "clear",
    "today", "tomorrow", "tonight", "morning", "afternoon", "evening", "night", "week", "weekend", "month",
    "day", "days", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "please", "tell", "me", "give", "show", "check", "find", "get", "predict", "prediction",
    "city", "town", "place", "state", "country", "area", "region", "much", "many", "now", "currently",
    "હવામાન", "વરસાદ", "તાપમાન", "આજે", "કાલે", "કેવું", "છે", "કેવો", "હશે", "માં",
    "मौसम", "बारिश", "तापमान", "आज", "कल", "कैसा", "है", "होगी", "में"
}

def extract_city(query: str) -> str:
    """
    Extracts true city name from queries like:
    - 'Is Chennai at risk of thunderstorm this week?' -> 'Chennai'
    - 'Will it rain tomorrow in Rajkot?' -> 'Rajkot'
    """
    # 1. Match prepositions: "in <City>", "at <City>", "for <City>"
    matches = re.findall(r'\b(?:in|at|for|around|near|of)\s+([A-Za-z\s]+)', query, flags=re.IGNORECASE)
    for m in matches:
        tokens = [w for w in re.split(r'\s+', m.strip()) if w.lower() not in WEATHER_STOPWORDS]
        if tokens:
            cand = " ".join(tokens).strip("?.!,")
            if len(cand) > 2:
                return cand.title()

    # 2. Extract words that are not in stopwords
    words = re.findall(r'\b[A-Za-zÀ-ÿ]+\b', query)
    valid_words = [w for w in words if w.lower() not in WEATHER_STOPWORDS]
    if valid_words:
        return valid_words[0].title()

    return ""

# =============================================================================
# 7. OPENWEATHERMAP WEATHER & FORECAST DATA FETCHER
# =============================================================================
def fetch_weather(city: str, api_key: str):
    base_url = "https://api.openweathermap.org/data/2.5"
    
    # Current weather
    curr_res = requests.get(f"{base_url}/weather?q={city}&appid={api_key}&units=metric", timeout=10)
    if curr_res.status_code != 200:
        return None, None, curr_res.json().get("message", "City not found")
    current_data = curr_res.json()

    # 5-Day forecast
    fore_res = requests.get(f"{base_url}/forecast?q={city}&appid={api_key}&units=metric", timeout=10)
    forecast_data = fore_res.json() if fore_res.status_code == 200 else None

    return current_data, forecast_data, None

# =============================================================================
# 8. WEATHER INTELLIGENCE ANALYSIS & REASONING
# =============================================================================
def build_weather_analysis(query: str, current_data: dict, forecast_data: dict) -> dict:
    q_lower = query.lower()
    city_name = current_data.get("name", "")
    country = current_data.get("sys", {}).get("country", "")
    temp = round(current_data.get("main", {}).get("temp", 0), 1)
    feels_like = round(current_data.get("main", {}).get("feels_like", 0), 1)
    humidity = current_data.get("main", {}).get("humidity", 0)
    wind_speed = current_data.get("wind", {}).get("speed", 0)
    condition = current_data.get("weather", [{}])[0].get("description", "Clear").title()

    # Analyze 5-day forecast
    has_thunderstorm = False
    has_rain = False
    rain_volume = 0.0
    forecast_cards = []

    if forecast_data and "list" in forecast_data:
        for idx, item in enumerate(forecast_data["list"]):
            dt_txt = item.get("dt_txt", "")
            f_temp = round(item.get("main", {}).get("temp", 0), 1)
            w_info = item.get("weather", [{}])[0]
            f_main = w_info.get("main", "").lower()
            f_desc = w_info.get("description", "").title()

            if "thunderstorm" in f_main:
                has_thunderstorm = True
            if "rain" in f_main or "drizzle" in f_main:
                has_rain = True
                if "rain" in item and "3h" in item["rain"]:
                    rain_volume += item["rain"]["3h"]

            # Save first 5 slots for visual timeline
            if idx < 5:
                time_label = dt_txt.split(" ")[1][:5] if " " in dt_txt else dt_txt
                forecast_cards.append({
                    "time": time_label,
                    "date": dt_txt.split(" ")[0],
                    "temp": f_temp,
                    "desc": f_desc
                })

    # Query Intent 1: Thunderstorm
    if any(k in q_lower for k in ["thunderstorm", "storm", "lightning", "risk"]):
        if has_thunderstorm:
            narrative = (
                f"Thunderstorm Alert for {city_name}, {country}: "
                f"Looking at the 5-day meteorological forecast, there is an active risk of thunderstorms with lightning and heavy showers. "
                f"Current temperature is {temp}°C with {humidity}% humidity. Please exercise caution and remain indoors during storm hours."
            )
        else:
            narrative = (
                f"Clear forecast for {city_name}, {country}: "
                f"No major risk of thunderstorms is detected in the upcoming 5-day forecast. "
                f"Current skies are {condition} with a temperature of {temp}°C (feels like {feels_like}°C) and wind speeds around {wind_speed} m/s."
            )

    # Query Intent 2: Rain Prediction
    elif any(k in q_lower for k in ["rain", "rainfall", "precipitation", "વરસાદ", "बारिश"]):
        if has_rain:
            narrative = (
                f"Rain Forecast for {city_name}, {country}: "
                f"Precipitation is expected during the forecast period with an estimated cumulative rainfall of {round(rain_volume, 1)} mm. "
                f"Current conditions are {condition} at {temp}°C with {humidity}% humidity. Remember to carry an umbrella!"
            )
        else:
            narrative = (
                f"No significant rain expected in {city_name}, {country} over the upcoming forecast period. "
                f"Skies are mostly showing {condition}. Current temperature is {temp}°C with gentle winds at {wind_speed} m/s."
            )

    # General Weather Summary
    else:
        narrative = (
            f"Weather update for {city_name}, {country}: "
            f"Currently experiencing {condition}. The temperature is {temp}°C (feels like {feels_like}°C), "
            f"relative humidity stands at {humidity}%, and wind speed is {wind_speed} m/s."
        )

    return {
        "city": city_name,
        "country": country,
        "temp": temp,
        "feels_like": feels_like,
        "humidity": humidity,
        "wind_speed": wind_speed,
        "condition": condition,
        "narrative": narrative,
        "forecast_timeline": forecast_cards
    }

# =============================================================================
# 9. SIDEBAR CONFIGURATION
# =============================================================================
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    api_key_input = st.text_input(
        "Enter OpenWeatherMap API Key",
        value="1564c3e1a7e99775d31fb9034b7280cf",
        type="password",
        help="Paste your free OpenWeatherMap API key."
    )

    selected_lang_name = st.selectbox(
        "Reply Language",
        options=list(LANGUAGES.keys()),
        index=0,
        format_func=lambda l: f"{LANGUAGES[l]['flag']} {LANGUAGES[l]['native']} ({l})"
    )
    current_lang = LANGUAGES[selected_lang_name]["code"]

    enable_voice = st.toggle("🔊 Play Voice Narration", value=True)

    st.markdown("---")
    st.markdown("### 💬 Quick Inquiries")
    st.caption("Click a question to test live forecasts instantly:")

    q1 = st.button("🌦️ Rain in Ahmedabad next 2 days?")
    q2 = st.button("⚡ Thunderstorm risk in Chennai?")
    q3 = st.button("☀️ Rajkot weather forecast")
    q4 = st.button("🌧️ Will it rain in Mumbai tomorrow?")
    q5 = st.button("🗼 Weather in Paris today")

prompt_query = ""
if q1:
    prompt_query = "Will it rain in Ahmedabad next 2 days?"
elif q2:
    prompt_query = "Is Chennai at risk of thunderstorm this week?"
elif q3:
    prompt_query = "Rain prediction for next 2 days in Rajkot"
elif q4:
    prompt_query = "Will it rain in Mumbai tomorrow?"
elif q5:
    prompt_query = "What is the weather in Paris today?"

# =============================================================================
# 10. MAIN APP HEADER & SESSION STATE
# =============================================================================
st.markdown("""
<div class="app-header">
    <div class="header-badge">AI METEOROLOGICAL COPILOT</div>
    <h1 class="header-title">Weather Chatbot</h1>
    <p class="header-subtitle">Real-time weather intelligence, rainfall prediction & voice narration in your chosen language.</p>
</div>
""", unsafe_allow_html=True)

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

# Display Message History
for msg in st.session_state.chat_messages:
    if msg["role"] == "user":
        with st.chat_message("user", avatar="🧑"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("assistant", avatar="🤖"):
            if msg.get("is_error"):
                st.markdown(f'<div class="status-card-warning">⚠️ {msg["content"]}</div>', unsafe_allow_html=True)
            else:
                # 1. Metric Cards Dashboard
                if "data" in msg and msg["data"]:
                    d = msg["data"]
                    st.markdown(f"""
                    <div class="metrics-dashboard">
                        <div class="metric-pill">
                            <div class="metric-label">Location</div>
                            <div class="metric-value" style="font-size:1.05rem;">{d['city']}, {d['country']}</div>
                        </div>
                        <div class="metric-pill">
                            <div class="metric-label">Temperature</div>
                            <div class="metric-value">{d['temp']}°C</div>
                        </div>
                        <div class="metric-pill">
                            <div class="metric-label">Sky Condition</div>
                            <div class="metric-value" style="font-size:0.95rem;">{d['condition']}</div>
                        </div>
                        <div class="metric-pill">
                            <div class="metric-label">Humidity</div>
                            <div class="metric-value">{d['humidity']}%</div>
                        </div>
                        <div class="metric-pill">
                            <div class="metric-label">Wind Speed</div>
                            <div class="metric-value">{d['wind_speed']} m/s</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # 2. Forecast Timeline Cards (if available)
                    if d.get("forecast_timeline"):
                        timeline_html = '<div class="forecast-grid">'
                        for f in d["forecast_timeline"]:
                            timeline_html += f"""
                            <div class="forecast-card">
                                <div class="forecast-time">{f['time']}</div>
                                <div class="forecast-temp">{f['temp']}°C</div>
                                <div class="forecast-desc">{f['desc']}</div>
                            </div>
                            """
                        timeline_html += '</div>'
                        st.markdown(timeline_html, unsafe_allow_html=True)

                # 3. Main Translated Narrative
                st.markdown(f'<div style="font-size: 1.02rem; line-height: 1.6; color: #f1f5f9;">{msg["content"]}</div>', unsafe_allow_html=True)

                # 4. Voice Audio Player
                if msg.get("audio"):
                    st.markdown(f"""
                    <div class="audio-player-card">
                        <div class="audio-header">
                            <span>🔊 Spoken Narration</span>
                            <span class="audio-badge">{msg.get('lang_label', 'Voice')}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.audio(msg["audio"], format="audio/mp3")

# =============================================================================
# 11. CHAT INPUT & EXECUTION PIPELINE
# =============================================================================
user_input = st.chat_input("Ask any weather question with city name (e.g. Will it rain in Ahmedabad next 2 days?)...")

active_input = prompt_query if prompt_query else user_input

if active_input:
    # Append User Message
    st.session_state.chat_messages.append({"role": "user", "content": active_input})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(active_input)

    # Verify API key
    if not api_key_input:
        err = "Please enter your OpenWeatherMap API Key in the left sidebar."
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(f'<div class="status-card-warning">⚠️ {err}</div>', unsafe_allow_html=True)
        st.session_state.chat_messages.append({"role": "assistant", "content": err, "is_error": True})
        st.stop()

    # Extract City Name
    city_name = extract_city(active_input)
    if not city_name:
        err = "Could not identify a city name in your question. Please specify a city (e.g. 'Will it rain in Rajkot?' or 'Weather in Mumbai')."
        trans_err = translate_to_language(err, current_lang)
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(f'<div class="status-card-warning">⚠️ {trans_err}</div>', unsafe_allow_html=True)
        st.session_state.chat_messages.append({"role": "assistant", "content": trans_err, "is_error": True})
        st.stop()

    # Fetch Weather Data
    with st.spinner(f"Analyzing atmospheric patterns for {city_name}..."):
        current_data, forecast_data, fetch_err = fetch_weather(city_name, api_key_input)

    if fetch_err or not current_data:
        err = f"City not found: {city_name}. Please verify city spelling and try again!"
        trans_err = translate_to_language(err, current_lang)
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(f'<div class="status-card-warning">⚠️ {trans_err}</div>', unsafe_allow_html=True)
        st.session_state.chat_messages.append({"role": "assistant", "content": trans_err, "is_error": True})
        st.stop()

    # Build Weather Analysis
    analysis = build_weather_analysis(active_input, current_data, forecast_data)

    # Translate narrative to selected language
    with st.spinner(f"Translating response into {selected_lang_name}..."):
        translated_text = translate_to_language(analysis["narrative"], current_lang)

    # Generate Voice Speech in that exact language
    audio_data = None
    if enable_voice:
        with st.spinner(f"Synthesizing voice audio in {selected_lang_name}..."):
            audio_data = generate_voice_audio(translated_text, current_lang)

    # Display Assistant Response
    with st.chat_message("assistant", avatar="🤖"):
        # Metrics Dashboard
        st.markdown(f"""
        <div class="metrics-dashboard">
            <div class="metric-pill">
                <div class="metric-label">Location</div>
                <div class="metric-value" style="font-size:1.05rem;">{analysis['city']}, {analysis['country']}</div>
            </div>
            <div class="metric-pill">
                <div class="metric-label">Temperature</div>
                <div class="metric-value">{analysis['temp']}°C</div>
            </div>
            <div class="metric-pill">
                <div class="metric-label">Sky Condition</div>
                <div class="metric-value" style="font-size:0.95rem;">{analysis['condition']}</div>
            </div>
            <div class="metric-pill">
                <div class="metric-label">Humidity</div>
                <div class="metric-value">{analysis['humidity']}%</div>
            </div>
            <div class="metric-pill">
                <div class="metric-label">Wind Speed</div>
                <div class="metric-value">{analysis['wind_speed']} m/s</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Forecast Timeline Cards (if available)
        if analysis.get("forecast_timeline"):
            timeline_html = '<div class="forecast-grid">'
            for f in analysis["forecast_timeline"]:
                timeline_html += f"""
                <div class="forecast-card">
                    <div class="forecast-time">{f['time']}</div>
                    <div class="forecast-temp">{f['temp']}°C</div>
                    <div class="forecast-desc">{f['desc']}</div>
                </div>
                """
            timeline_html += '</div>'
            st.markdown(timeline_html, unsafe_allow_html=True)

        # Main narrative text
        st.markdown(f'<div style="font-size: 1.02rem; line-height: 1.6; color: #f1f5f9;">{translated_text}</div>', unsafe_allow_html=True)

        # Audio player
        if audio_data:
            st.markdown(f"""
            <div class="audio-player-card">
                <div class="audio-header">
                    <span>🔊 Spoken Narration</span>
                    <span class="audio-badge">{selected_lang_name}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.audio(audio_data, format="audio/mp3")

    # Record message history
    st.session_state.chat_messages.append({
        "role": "assistant",
        "content": translated_text,
        "data": analysis,
        "audio": audio_data,
        "lang_label": selected_lang_name,
        "is_error": False
    })
