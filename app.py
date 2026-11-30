import streamlit as st
import requests
import datetime
import re
import io
from deep_translator import GoogleTranslator
from gtts import gTTS

# -----------------------------------------------------------------------------
# Page Configuration & UI Theme (Matching dark blue sleek aesthetic)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Weather Chatbot",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark blue modern theme matching the exact screenshot design
st.markdown("""
<style>
    /* Main app background */
    .stApp {
        background-color: #0b1324;
        color: #f1f5f9;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #080e1c !important;
        border-right: 1px solid #1e293b;
    }
    
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #f8fafc;
        font-weight: 600;
    }

    /* Header title */
    .app-title-container {
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 24px;
        padding-top: 10px;
    }
    .app-title-icon {
        font-size: 2.2rem;
        background: #0284c7;
        padding: 6px 12px;
        border-radius: 12px;
        box-shadow: 0 4px 14px rgba(2, 132, 199, 0.4);
    }
    .app-title-text {
        font-size: 2rem;
        font-weight: 700;
        color: #38bdf8;
        letter-spacing: -0.5px;
    }

    /* Chat message styling */
    .stChatMessage {
        background-color: #121d33 !important;
        border: 1px solid #1e2e4a !important;
        border-radius: 14px !important;
        padding: 14px 18px !important;
        margin-bottom: 14px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    }
    
    /* Error message box */
    .error-card {
        background-color: #451117 !important;
        border: 1px solid #842029 !important;
        color: #fca5a5 !important;
        border-radius: 12px;
        padding: 14px 18px;
        font-size: 0.98rem;
        margin: 6px 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    /* Weather stats cards */
    .weather-card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
        gap: 10px;
        margin: 14px 0 10px 0;
    }
    .weather-stat-box {
        background: #17243e;
        border: 1px solid #23355b;
        border-radius: 10px;
        padding: 10px 12px;
        text-align: center;
    }
    .stat-label {
        font-size: 0.75rem;
        text-transform: uppercase;
        color: #94a3b8;
        letter-spacing: 0.5px;
    }
    .stat-value {
        font-size: 1.25rem;
        font-weight: 700;
        color: #38bdf8;
        margin-top: 4px;
    }

    /* Quick question pill buttons */
    .stButton > button {
        background-color: #13223f !important;
        color: #93c5fd !important;
        border: 1px solid #1e3a6a !important;
        border-radius: 20px !important;
        padding: 6px 14px !important;
        font-size: 0.85rem !important;
        transition: all 0.2s ease-in-out !important;
        text-align: left !important;
        width: 100% !important;
    }
    .stButton > button:hover {
        background-color: #1e3a6a !important;
        color: #ffffff !important;
        border-color: #38bdf8 !important;
        box-shadow: 0 0 10px rgba(56, 189, 248, 0.3) !important;
    }

    /* Audio player wrapper */
    .audio-wrapper {
        margin-top: 10px;
        padding-top: 8px;
        border-top: 1px dashed #23355b;
    }
    .audio-label {
        font-size: 0.82rem;
        color: #38bdf8;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        gap: 6px;
    }

    /* Chat input bar */
    [data-testid="stChatInput"] {
        border-color: #1e3a6a !important;
        border-radius: 12px !important;
    }
    [data-testid="stChatInput"] input {
        color: #f8fafc !important;
        background-color: #101a2f !important;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Language Configuration
# Supported: English, Gujarati, Hindi, French, Spanish
# -----------------------------------------------------------------------------
LANGUAGES = {
    "English": {"code": "en", "label": "English (Default)", "flag": "🇬🇧"},
    "Gujarati": {"code": "gu", "label": "ગુજરાતી (Gujarati)", "flag": "🇮🇳"},
    "Hindi": {"code": "hi", "label": "हिंदी (Hindi)", "flag": "🇮🇳"},
    "French": {"code": "fr", "label": "Français (French)", "flag": "🇫🇷"},
    "Spanish": {"code": "es", "label": "Español (Spanish)", "flag": "🇪🇸"}
}

# -----------------------------------------------------------------------------
# City Extraction & NLP Logic
# Solves the issue where phrases like "at risk of thunderstorm" mistakenly extracted "Risk of thunderstorm"
# -----------------------------------------------------------------------------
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

def extract_city_from_query(query: str) -> str:
    """
    Accurately extracts city name from complex natural language queries.
    Handles sentences like:
    - 'Is Chennai at risk of thunderstorm this week?' -> 'Chennai'
    - 'Will it rain in Ahmedabad next 2 days?' -> 'Ahmedabad'
    - 'Weather in New York' -> 'New York'
    """
    clean_query = query.strip()
    
    # 1. Pattern: "in <City>", "at <City>", "for <City>" followed by proper city name
    # We ensure we don't capture weather words like "risk", "thunderstorm", "rain"
    preposition_matches = re.findall(r'\b(?:in|at|for|around|near|of)\s+([A-Za-z\s]+)', clean_query, flags=re.IGNORECASE)
    for match in preposition_matches:
        candidate_words = [w for w in re.split(r'\s+', match.strip()) if w.lower() not in WEATHER_STOPWORDS]
        if candidate_words:
            candidate = " ".join(candidate_words).strip("?.!,")
            if candidate and len(candidate) > 2:
                return candidate.title()

    # 2. Extract capitalized proper nouns that are not in the stopword list
    words = re.findall(r'\b[A-Za-zÀ-ÿ]+\b', clean_query)
    candidates = [w for w in words if w.lower() not in WEATHER_STOPWORDS]
    
    if candidates:
        # Check if first candidate or sequence forms a city name
        return candidates[0].title()

    return ""

# -----------------------------------------------------------------------------
# OpenWeatherMap API Integration
# -----------------------------------------------------------------------------
def get_weather_data(city: str, api_key: str):
    """
    Fetches both current weather and 5-day forecast for comprehensive answers
    including rain prediction and thunderstorm risk.
    """
    base_url = "https://api.openweathermap.org/data/2.5"
    
    # Current weather
    current_url = f"{base_url}/weather?q={city}&appid={api_key}&units=metric"
    curr_resp = requests.get(current_url, timeout=10)
    
    if curr_resp.status_code != 200:
        return None, None, curr_resp.json().get("message", "City not found")
        
    current_data = curr_resp.json()
    
    # 5-day / 3-hour forecast
    forecast_url = f"{base_url}/forecast?q={city}&appid={api_key}&units=metric"
    fore_resp = requests.get(forecast_url, timeout=10)
    forecast_data = fore_resp.json() if fore_resp.status_code == 200 else None
    
    return current_data, forecast_data, None

# -----------------------------------------------------------------------------
# Weather Response Generation & Natural Language Reasoning
# -----------------------------------------------------------------------------
def analyze_weather(query: str, city: str, current_data: dict, forecast_data: dict) -> dict:
    """
    Analyzes user intent (Thunderstorm, Rain, Temperature, General) and builds
    a detailed and clean natural language report.
    """
    q_lower = query.lower()
    city_name = current_data.get("name", city)
    country = current_data.get("sys", {}).get("country", "")
    temp = round(current_data.get("main", {}).get("temp", 0), 1)
    feels_like = round(current_data.get("main", {}).get("feels_like", 0), 1)
    humidity = current_data.get("main", {}).get("humidity", 0)
    condition = current_data.get("weather", [{}])[0].get("description", "clear sky").title()
    wind_speed = current_data.get("wind", {}).get("speed", 0)

    # Inspect forecast for rain and thunderstorms
    thunderstorm_detected = False
    thunderstorm_times = []
    rain_detected = False
    rain_times = []
    total_rain_volume = 0.0

    if forecast_data and "list" in forecast_data:
        for item in forecast_data["list"]:
            dt_txt = item.get("dt_txt", "")
            w_list = item.get("weather", [])
            for w in w_list:
                main_condition = w.get("main", "").lower()
                desc = w.get("description", "").lower()
                
                # Check for thunderstorm
                if "thunderstorm" in main_condition or "thunderstorm" in desc:
                    thunderstorm_detected = True
                    if len(thunderstorm_times) < 3:
                        thunderstorm_times.append(dt_txt)
                        
                # Check for rain
                if "rain" in main_condition or "drizzle" in main_condition:
                    rain_detected = True
                    if len(rain_times) < 3:
                        rain_times.append(dt_txt)
                        
            # Accumulate rainfall
            if "rain" in item and "3h" in item["rain"]:
                total_rain_volume += item["rain"]["3h"]

    # Specific Query: Thunderstorm risk check
    if any(k in q_lower for k in ["thunderstorm", "storm", "lightning", "risk"]):
        if thunderstorm_detected:
            text = (
                f"⚠️ Thunderstorm Alert for {city_name}, {country}!\n\n"
                f"Yes, looking at the 5-day meteorological forecast, there is a distinct risk of thunderstorms in {city_name}. "
                f"Active storm activity or thunderstorm showers are predicted around: {', '.join(thunderstorm_times)}. "
                f"Current temperature is {temp}°C with {humidity}% humidity and wind speeds around {wind_speed} m/s. "
                f"Please take necessary safety precautions and stay indoors during heavy thunder."
            )
        else:
            text = (
                f"Good news! Currently, there is NO major risk of thunderstorms for {city_name}, {country} in the upcoming 5-day forecast.\n\n"
                f"Current conditions are {condition} with a temperature of {temp}°C (feels like {feels_like}°C), humidity at {humidity}%, and wind speed at {wind_speed} m/s."
            )

    # Specific Query: Rain Prediction
    elif any(k in q_lower for k in ["rain", "rainfall", "raining", "rainy", "precipitation", "વરસાદ", "बारिश"]):
        if rain_detected:
            text = (
                f"🌧️ Rain Forecast for {city_name}, {country}:\n\n"
                f"Yes, rainfall is predicted for {city_name} in the upcoming forecast period. "
                f"Expected rain windows include: {', '.join(rain_times)}. "
                f"Estimated cumulative precipitation is around {round(total_rain_volume, 1)} mm. "
                f"Current temperature is {temp}°C with {condition} and {humidity}% humidity. Remember to carry an umbrella!"
            )
        else:
            text = (
                f"☀️ No significant rain is expected in {city_name}, {country} over the next few days.\n\n"
                f"Skies are primarily showing {condition}. Current temperature is {temp}°C with {humidity}% humidity and gentle winds."
            )

    # General Weather summary
    else:
        text = (
            f"🌤️ Current Weather in {city_name}, {country}:\n\n"
            f"The sky is experiencing {condition}. The current temperature is {temp}°C (feels like {feels_like}°C). "
            f"Relative humidity is {humidity}% with wind traveling at {wind_speed} m/s."
        )

    return {
        "text": text,
        "city_name": city_name,
        "country": country,
        "temp": temp,
        "condition": condition,
        "humidity": humidity,
        "wind_speed": wind_speed
    }

# -----------------------------------------------------------------------------
# Translation Service with Bulletproof Fallbacks (Never gets blocked on Streamlit Cloud)
# -----------------------------------------------------------------------------
def translate_text(text: str, target_lang_code: str) -> tuple[str, str]:
    """
    Translates response text to English, Gujarati, Hindi, French, or Spanish.
    Uses Google's client=gtx endpoint first (which never gets rate-limited/blocked
    on AWS/Streamlit Cloud servers), followed by deep-translator and MyMemory backups.
    Returns: (translated_text, audio_language_code)
    """
    if not text or target_lang_code == "en":
        return text, "en"

    import urllib.parse

    # 1. Primary: Google Translate Chrome Client API (client=gtx)
    # This bypasses the AWS IP rate-limiting that causes "Translation service is busy"
    try:
        encoded_query = urllib.parse.quote(text)
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={target_lang_code}&dt=t&q={encoded_query}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        res = requests.get(url, headers=headers, timeout=6)
        if res.status_code == 200:
            json_data = res.json()
            if json_data and json_data[0]:
                segments = [seg[0] for seg in json_data[0] if seg and seg[0]]
                translated = "".join(segments).strip()
                if translated:
                    return translated, target_lang_code
    except Exception:
        pass

    # 2. Secondary Fallback: deep-translator (GoogleTranslator)
    try:
        from deep_translator import GoogleTranslator
        translator = GoogleTranslator(source="auto", target=target_lang_code)
        translated = translator.translate(text)
        if translated and translated.strip():
            return translated.strip(), target_lang_code
    except Exception:
        pass

    # 3. Tertiary Fallback: deep-translator (MyMemoryTranslator)
    try:
        from deep_translator import MyMemoryTranslator
        translator = MyMemoryTranslator(source="en", target=target_lang_code)
        translated = translator.translate(text)
        if translated and translated.strip():
            return translated.strip(), target_lang_code
    except Exception:
        pass

    # If completely disconnected, return original English
    return text, "en"

# -----------------------------------------------------------------------------
# Text-To-Speech (gTTS) Audio Synthesis
# -----------------------------------------------------------------------------
def generate_speech_audio(text: str, lang_code: str) -> bytes:
    """
    Synthesizes speech in Gujarati (gu), Hindi (hi), French (fr), Spanish (es),
    or English (en) and returns MP3 audio bytes.
    """
    try:
        # Clean text for clear vocalization (remove markdown symbols, URLs, asterisks)
        clean = re.sub(r'[*#_`\[\]()>-]', ' ', text)
        clean = re.sub(r'http\S+|www\S+', '', clean)
        # Remove emojis and extra whitespace
        clean = re.sub(r'[^\w\s,.\'?!।\u0A80-\u0AFF\u0900-\u097F]', '', clean, flags=re.UNICODE)
        clean = " ".join(clean.split())
        
        if not clean.strip():
            return None

        # Generate audio buffer
        tts = gTTS(text=clean, lang=lang_code, slow=False)
        audio_stream = io.BytesIO()
        tts.write_to_fp(audio_stream)
        audio_stream.seek(0)
        return audio_stream.getvalue()
    except Exception:
        return None

# -----------------------------------------------------------------------------
# Sidebar: Settings & Language Selector
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    
    # OpenWeatherMap API Key
    api_key_input = st.text_input(
        "Enter OpenWeatherMap API Key",
        value="1564c3e1a7e99775d31fb9034b7280cf",  # Configured key or enter your own
        type="password",
        help="Get your free API Key from https://home.openweathermap.org/api_keys"
    )

    # Reply Language Dropdown (English, Gujarati, Hindi, French, Spanish)
    selected_language_name = st.selectbox(
        "Reply Language",
        options=list(LANGUAGES.keys()),
        index=0,
        format_func=lambda lang: f"{LANGUAGES[lang]['flag']} {LANGUAGES[lang]['label']}"
    )
    current_lang_info = LANGUAGES[selected_language_name]
    lang_code = current_lang_info["code"]

    # Voice Audio Enablement
    enable_audio = st.toggle("🔊 Voice Audio Output", value=True, help="Synthesizes and plays vocal response in the selected language")

    st.markdown("---")
    st.markdown("### 💬 Quick Questions")
    st.caption("Click a question, then type your city name in the chat!")
    
    st.markdown("#### ☔ Rain Prediction")
    quick_q1 = st.button("Will it rain tomorrow in [city]?")
    quick_q2 = st.button("Rain prediction for next 2 days in [city]?")
    quick_q3 = st.button("How much rainfall in [city] this week?")
    quick_q4 = st.button("Chance of rain in [city] next 3 days?")
    quick_q5 = st.button("Is [city] at risk of thunderstorm this week?")

# Handle Quick Questions template injection
prefilled_query = ""
if quick_q1:
    prefilled_query = "Will it rain tomorrow in Ahmedabad?"
elif quick_q2:
    prefilled_query = "Rain prediction for next 2 days in Mumbai?"
elif quick_q3:
    prefilled_query = "How much rainfall in Chennai this week?"
elif quick_q4:
    prefilled_query = "Chance of rain in Delhi next 3 days?"
elif quick_q5:
    prefilled_query = "Is Chennai at risk of thunderstorm this week?"

# -----------------------------------------------------------------------------
# Main Application Interface
# -----------------------------------------------------------------------------
st.markdown("""
<div class="app-title-container">
    <div class="app-title-icon">🌧️</div>
    <div class="app-title-text">Weather Chatbot</div>
</div>
""", unsafe_allow_html=True)

# Initialize Session State Messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Conversation History
for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user", avatar="🧑"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("assistant", avatar="🤖"):
            if msg.get("is_error"):
                st.markdown(f"""
                <div class="error-card">
                    ⚠️ {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
            else:
                # Weather stats grid if available
                if "stats" in msg and msg["stats"]:
                    s = msg["stats"]
                    st.markdown(f"""
                    <div class="weather-card-grid">
                        <div class="weather-stat-box">
                            <div class="stat-label">Location</div>
                            <div class="stat-value">{s['city_name']}</div>
                        </div>
                        <div class="weather-stat-box">
                            <div class="stat-label">Temperature</div>
                            <div class="stat-value">{s['temp']}°C</div>
                        </div>
                        <div class="weather-stat-box">
                            <div class="stat-label">Condition</div>
                            <div class="stat-value" style="font-size: 1rem;">{s['condition']}</div>
                        </div>
                        <div class="weather-stat-box">
                            <div class="stat-label">Humidity</div>
                            <div class="stat-value">{s['humidity']}%</div>
                        </div>
                        <div class="weather-stat-box">
                            <div class="stat-label">Wind</div>
                            <div class="stat-value">{s['wind_speed']} m/s</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                st.markdown(msg["content"])
                
                # Audio Player
                if msg.get("audio"):
                    st.markdown(f"""
                    <div class="audio-wrapper">
                        <div class="audio-label">🔊 Spoken Response ({msg.get('lang_name', 'Voice')}):</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.audio(msg["audio"], format="audio/mp3")

# -----------------------------------------------------------------------------
# Chat Input & Response Processing
# -----------------------------------------------------------------------------
user_query = st.chat_input(
    placeholder="Type your weather question with city name... e.g. Will it rain in Ahmedabad next 2 days?"
)

# Use prefilled query from quick questions if clicked
active_query = prefilled_query if prefilled_query else user_query

if active_query:
    # 1. Display User Message
    st.session_state.messages.append({"role": "user", "content": active_query})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(active_query)

    # 2. Check API Key
    if not api_key_input:
        error_msg = "Please enter your OpenWeatherMap API Key in the left sidebar to continue!"
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(f'<div class="error-card">⚠️ {error_msg}</div>', unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": error_msg, "is_error": True})
        st.stop()

    # 3. Extract City Name with smart NLP
    city = extract_city_from_query(active_query)
    
    if not city:
        error_msg = "Could not identify a city name in your question. Please include a city name (e.g., 'Weather in Chennai' or 'Will it rain in Ahmedabad?')."
        translated_err, _ = translate_text(error_msg, lang_code)
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(f'<div class="error-card">⚠️ {translated_err}</div>', unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": translated_err, "is_error": True})
        st.stop()

    # 4. Fetch Weather Data
    with st.spinner(f"Fetching weather intelligence for {city}..."):
        current_data, forecast_data, api_error = get_weather_data(city, api_key_input)

    # If city not found from API
    if api_error or not current_data:
        err_text = f"City not found: {city}. Please check the spelling and try again!"
        translated_err, _ = translate_text(err_text, lang_code)
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(f'<div class="error-card">⚠️ {translated_err}</div>', unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": translated_err, "is_error": True})
        st.stop()

    # 5. Analyze weather conditions and create English base answer
    analysis = analyze_weather(active_query, city, current_data, forecast_data)
    base_response = analysis["text"]

    # 6. Translate to Selected Language (Gujarati, Hindi, French, Spanish, English)
    with st.spinner(f"Translating response to {selected_language_name}..."):
        translated_response, speech_lang = translate_text(base_response, lang_code)

    # 7. Generate Audio (Voice Synthesis in Target Language)
    audio_bytes = None
    if enable_audio:
        with st.spinner(f"Generating audio voice in {selected_language_name}..."):
            audio_bytes = generate_speech_audio(translated_response, speech_lang)

    # 8. Render Assistant Response
    with st.chat_message("assistant", avatar="🤖"):
        # Stats summary row
        st.markdown(f"""
        <div class="weather-card-grid">
            <div class="weather-stat-box">
                <div class="stat-label">Location</div>
                <div class="stat-value">{analysis['city_name']}</div>
            </div>
            <div class="weather-stat-box">
                <div class="stat-label">Temperature</div>
                <div class="stat-value">{analysis['temp']}°C</div>
            </div>
            <div class="weather-stat-box">
                <div class="stat-label">Condition</div>
                <div class="stat-value" style="font-size: 1rem;">{analysis['condition']}</div>
            </div>
            <div class="weather-stat-box">
                <div class="stat-label">Humidity</div>
                <div class="stat-value">{analysis['humidity']}%</div>
            </div>
            <div class="weather-stat-box">
                <div class="stat-label">Wind</div>
                <div class="stat-value">{analysis['wind_speed']} m/s</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(translated_response)

        if audio_bytes:
            st.markdown(f"""
            <div class="audio-wrapper">
                <div class="audio-label">🔊 Spoken Response ({selected_language_name}):</div>
            </div>
            """, unsafe_allow_html=True)
            st.audio(audio_bytes, format="audio/mp3")

    # Save to session history
    st.session_state.messages.append({
        "role": "assistant",
        "content": translated_response,
        "audio": audio_bytes,
        "lang_name": selected_language_name,
        "stats": analysis,
        "is_error": False
    })
