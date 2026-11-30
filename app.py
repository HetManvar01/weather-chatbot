import streamlit as st
import requests
import datetime
import urllib.parse
import re
import io
import os
from deep_translator import GoogleTranslator
from gtts import gTTS

# =============================================================================
# 1. PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="Weather Chatbot",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# 2. DESIGN SYSTEM & PROFESSIONAL UI STYLING (CSS)
# Clean spacing, balanced margins, modern glassmorphism dark aesthetic
# Responsive 5-column metrics dashboard (no single card falling down)
# =============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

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
    }

    .stApp {
        background: radial-gradient(circle at 50% 0%, #111e38 0%, #080d1a 75%, #050811 100%);
        color: var(--text-primary);
        font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    }

    /* Streamlit Main Container Spacing Fix */
    div.block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3.5rem !important;
        max-width: 950px !important;
        margin: 0 auto !important;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #070c17 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.06) !important;
    }
    [data-testid="stSidebar"] div.block-container {
        padding-top: 1.2rem !important;
        padding-left: 1.1rem !important;
        padding-right: 1.1rem !important;
    }

    /* App Header Banner */
    .app-header {
        background: linear-gradient(135deg, rgba(20, 33, 61, 0.7) 0%, rgba(13, 21, 38, 0.7) 100%);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 1.2rem 1.6rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 8px 24px -8px rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(12px);
    }
    .header-title {
        font-size: 1.9rem;
        font-weight: 700;
        background: linear-gradient(135deg, #ffffff 0%, #38bdf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        line-height: 1.2;
    }
    .header-subtitle {
        color: var(--text-secondary);
        font-size: 0.9rem;
        margin-top: 5px;
        margin-bottom: 0;
    }

    /* Chat Messages Layout */
    .stChatMessage {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 15px !important;
        padding: 15px 18px !important;
        margin-bottom: 12px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25) !important;
        backdrop-filter: blur(10px) !important;
    }

    /* Metric Dashboard Grid - Perfect 5-column balanced row */
    .metrics-dashboard {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 8px;
        margin: 10px 0 14px 0;
    }
    @media (max-width: 768px) {
        .metrics-dashboard {
            grid-template-columns: repeat(2, 1fr);
        }
    }

    .metric-pill {
        background: rgba(14, 23, 42, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 10px 8px;
        text-align: center;
        transition: transform 0.15s ease, border-color 0.15s ease;
        display: flex;
        flex-direction: column;
        justify-content: center;
        min-height: 72px;
    }
    .metric-pill:hover {
        border-color: var(--border-focus);
        transform: translateY(-2px);
    }
    .metric-label {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: var(--text-secondary);
        font-weight: 600;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.12rem;
        font-weight: 700;
        color: var(--accent-cyan);
        font-family: 'JetBrains Mono', monospace;
        line-height: 1.2;
        word-break: break-word;
    }

    /* Audio Player Card */
    .audio-player-card {
        background: linear-gradient(135deg, rgba(14, 26, 49, 0.9) 0%, rgba(9, 17, 34, 0.9) 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 12px;
        padding: 10px 14px;
        margin-top: 12px;
    }
    .audio-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;
        font-size: 0.82rem;
        color: var(--accent-cyan);
        font-weight: 600;
    }
    .audio-badge {
        background: rgba(56, 189, 248, 0.15);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 6px;
        padding: 2px 8px;
        font-size: 0.72rem;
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

    /* Quick Question Buttons */
    .stButton > button {
        background: #0f192e !important;
        color: #bae6fd !important;
        border: 1px solid #1e3a6a !important;
        border-radius: 10px !important;
        padding: 7px 12px !important;
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        width: 100% !important;
        text-align: left !important;
        transition: all 0.2s ease !important;
        margin-bottom: 2px !important;
    }
    .stButton > button:hover {
        background: #1e3a6a !important;
        color: #ffffff !important;
        border-color: #38bdf8 !important;
        box-shadow: 0 4px 10px rgba(56, 189, 248, 0.2) !important;
    }

    /* Chat Input Bar */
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
# 3. MULTILINGUAL SUPPORT & LOCALIZED LABELS DICTIONARY
# Every single detail (labels, city, country, status) translates to chosen language
# =============================================================================
LANGUAGES = {
    "English": {"code": "en", "native": "English", "flag": "🇬🇧"},
    "Gujarati": {"code": "gu", "native": "ગુજરાતી", "flag": "🇮🇳"},
    "Hindi": {"code": "hi", "native": "हिंदी", "flag": "🇮🇳"},
    "French": {"code": "fr", "native": "Français", "flag": "🇫🇷"},
    "Spanish": {"code": "es", "native": "Español", "flag": "🇪🇸"}
}

# Card Labels translated into each language
UI_LABELS = {
    "en": {
        "location": "Location",
        "temperature": "Temperature",
        "sky_condition": "Sky Condition",
        "humidity": "Humidity",
        "wind_speed": "Wind Speed",
        "spoken_narration": "Spoken Narration"
    },
    "gu": {
        "location": "સ્થળ",
        "temperature": "તાપમાન",
        "sky_condition": "આકાશની સ્થિતિ",
        "humidity": "ભેજ",
        "wind_speed": "પવનની ગતિ",
        "spoken_narration": "ગુજરાતી અવાજ"
    },
    "hi": {
        "location": "स्थान",
        "temperature": "तापमान",
        "sky_condition": "आसमान की स्थिति",
        "humidity": "नमी",
        "wind_speed": "हवा की गति",
        "spoken_narration": "हिंदी आवाज"
    },
    "fr": {
        "location": "Lieu",
        "temperature": "Température",
        "sky_condition": "Conditions météo",
        "humidity": "Humidité",
        "wind_speed": "Vitesse du vent",
        "spoken_narration": "Voix française"
    },
    "es": {
        "location": "Ubicación",
        "temperature": "Temperatura",
        "sky_condition": "Estado del cielo",
        "humidity": "Humedad",
        "wind_speed": "Velocidad del viento",
        "spoken_narration": "Voz en español"
    }
}

# Country code mapper: Replaces cryptic codes like 'IN' with full localized country names
COUNTRY_NAMES = {
    "IN": {"en": "India", "gu": "ભારત", "hi": "भारत", "fr": "Inde", "es": "India"},
    "US": {"en": "USA", "gu": "અમેરિકા", "hi": "अमेरिका", "fr": "États-Unis", "es": "EE. UU."},
    "GB": {"en": "UK", "gu": "બ્રિટન", "hi": "ब्रिटेन", "fr": "Royaume-Uni", "es": "Reino Unido"},
    "FR": {"en": "France", "gu": "ફ્રાન્સ", "hi": "फ्रांस", "fr": "France", "es": "Francia"},
    "ES": {"en": "Spain", "gu": "સ્પેન", "hi": "સ્પેન", "fr": "Espagne", "es": "España"},
    "AE": {"en": "UAE", "gu": "યુએઈ", "hi": "यूएई", "fr": "Émirats arabes unis", "es": "EAU"},
    "CA": {"en": "Canada", "gu": "કેનેડા", "hi": "कनाडा", "fr": "Canada", "es": "Canadá"},
    "AU": {"en": "Australia", "gu": "ઓસ્ટ્રેલિયા", "hi": "ऑस्ट्रेलिया", "fr": "Australie", "es": "Australia"},
    "DE": {"en": "Germany", "gu": "જર્મની", "hi": "जर्मनी", "fr": "Allemagne", "es": "Alemania"},
    "JP": {"en": "Japan", "gu": "જાપાન", "hi": "जापान", "fr": "Japon", "es": "Japón"},
}

def get_country_name(country_code: str, lang_code: str) -> str:
    code = (country_code or "").upper().strip()
    if code in COUNTRY_NAMES:
        return COUNTRY_NAMES[code].get(lang_code, COUNTRY_NAMES[code]["en"])
    return code

# Digits Localization (Gujarati: ૦-૯, Hindi: ०-९, English/French/Spanish: 0-9)
GUJARATI_DIGITS = str.maketrans("0123456789", "\u0AE6\u0AE7\u0AE8\u0AE9\u0AEA\u0AEB\u0AEC\u0AED\u0AEE\u0AEF")
HINDI_DIGITS = str.maketrans("0123456789", "\u0966\u0967\u0968\u0969\u096A\u096B\u096C\u096D\u096E\u096F")

def localize_digits(text: str, lang_code: str) -> str:
    if not text:
        return text
    text_str = str(text)
    if lang_code == "gu":
        return text_str.translate(GUJARATI_DIGITS)
    elif lang_code == "hi":
        return text_str.translate(HINDI_DIGITS)
    return text_str

# =============================================================================
# 4. BULLETPROOF TRANSLATION SYSTEM
# =============================================================================
def translate_to_language(text: str, target_code: str) -> str:
    if not text or target_code == "en":
        return text

    # Layer 1: Google Chrome Direct Client Endpoint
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

    # Layer 3: deep-translator (MyMemoryTranslator)
    try:
        from deep_translator import MyMemoryTranslator
        translated = MyMemoryTranslator(source="en", target=target_code).translate(text)
        if translated and translated.strip():
            return translated.strip()
    except Exception:
        pass

    return text

# =============================================================================
# 5. VOICE AUDIO SYNTHESIS (gTTS)
# =============================================================================
def generate_voice_audio(text: str, lang_code: str) -> bytes:
    try:
        clean = re.sub(r'[*#_`\[\]()>-]', ' ', text)
        clean = re.sub(r'http\S+|www\S+', '', clean)
        clean = re.sub(r'[^\w\s,.\'?!।\u0A80-\u0AFF\u0900-\u097F]', '', clean, flags=re.UNICODE)
        clean = " ".join(clean.split())

        if not clean.strip():
            return None

        tts = gTTS(text=clean, lang=lang_code, slow=False)
        audio_stream = io.BytesIO()
        tts.write_to_fp(audio_stream)
        audio_stream.seek(0)
        return audio_stream.getvalue()
    except Exception:
        return None

# =============================================================================
# 6. COMPREHENSIVE CITY EXTRACTION ENGINE
# Guarantees that "kya", "shu", "me", "ma" are NEVER mistaken for city names.
# =============================================================================
POPULAR_CITIES = {
    # Gujarat Cities & Towns
    "ahmedabad", "amdavad", "rajkot", "surat", "vadodara", "baroda", "gandhinagar",
    "bhavnagar", "jamnagar", "junagadh", "anand", "nadiad", "morbi", "surendranagar",
    "bharuch", "porbandar", "gandhidham", "bhuj", "navsari", "valsad", "vapi",
    "mehsana", "patan", "palanpur", "godhra", "himatnagar", "amreli", "botad",
    "veraval", "somnath", "dwarka", "ankleshwar", "deesa", "modasa", "gondal",
    "jetpur", "dhoraji", "keshod", "una", "mandvi", "mundra", "khambhat",
    
    # Major Indian Metro Cities & Capitals
    "mumbai", "delhi", "new delhi", "bengaluru", "bangalore", "chennai", "kolkata",
    "hyderabad", "pune", "jaipur", "lucknow", "kanpur", "nagpur", "indore",
    "bhopal", "patna", "chandigarh", "coimbatore", "kochi", "cochin", "thiruvananthapuram",
    "trivandrum", "visakhapatnam", "vizag", "varanasi", "banaras", "kashi", "agra",
    "amritsar", "jodhpur", "udaipur", "shimla", "manali", "dehradun", "rishikesh",
    "haridwar", "srinagar", "jammu", "guwahati", "goa", "panaji", "mangalore",
    "mysore", "mysuru", "ranchi", "raipur", "bhubaneswar", "cuttack", "jamshedpur",
    
    # International Cities
    "london", "paris", "new york", "dubai", "singapore", "tokyo", "sydney",
    "melbourne", "toronto", "vancouver", "berlin", "rome", "madrid", "barcelona",
    "moscow", "beijing", "shanghai", "hong kong", "bangkok", "kuala lumpur",
    "los angeles", "chicago", "san francisco", "miami", "doha", "abu dhabi", "riyadh"
}

WEATHER_STOPWORDS = {
    # Hinglish & Hindi question words and prepositions
    "kya", "kaha", "kahan", "kab", "kaise", "kaisa", "kaisi", "kaise", "kitna", "kitni", "kitne",
    "kyun", "kyu", "kisko", "kise", "kon", "kaun", "kiska", "kiski", "kiske",
    "me", "mein", "par", "se", "ko", "ka", "ki", "ke", "hai", "hain", "tha", "thi", "the", "hoga",
    "hogi", "honge", "hote", "hoti", "hona", "rahega", "rahegi", "rahenge", "padega", "padegi",
    "batao", "bataiye", "bata", "bolo", "dekho", "aaj", "kal", "parso", "ab", "abhi",
    "baarish", "barish", "barsat", "mausam", "tapman", "hava", "hawa", "dhoop", "thand", "thandi",
    "garmi", "toofan", "tufan", "aandhi", "bijli",
    
    # Gujlish & Gujarati question words and prepositions
    "shu", "su", "kya", "kyaare", "kyare", "kevu", "kevo", "keva", "kevi", "ketlu", "ketla", "ketli",
    "kem", "kone", "konu", "koni", "kona", "thashe", "thase", "hashe", "hase", "padse", "padashe",
    "batav", "batavo", "aavse", "aavashe", "jo", "jovo", "rehse", "rehase", "chhe", "che", "hato",
    "hati", "hata", "hatu", "ma", "maa", "man", "athi", "par", "nu", "ni", "na", "no", "ne",
    "aaje", "kaale", "kale", "paramdivse", "havaman", "varsad", "tapman", "pavan", "tadko",
    "thandi", "garmi", "vavazodu", "vavadodu", "vijli",
    
    # English question words & auxiliary verbs
    "is", "are", "am", "was", "were", "will", "would", "shall", "should", "can", "could", "may",
    "might", "must", "do", "does", "did", "have", "has", "had", "what", "when", "where", "which",
    "who", "whom", "whose", "why", "how", "tell", "give", "predict", "prediction", "show", "find",
    "check", "get", "please", "any", "some", "all", "the", "a", "an", "in", "on", "at", "to", "for",
    "of", "from", "by", "with", "about", "around", "near", "this", "that", "these", "those",
    "today", "tomorrow", "yesterday", "tonight", "morning", "afternoon", "evening", "night",
    "day", "days", "week", "weeks", "month", "year", "weekend", "weather", "climate", "rain",
    "rainfall", "raining", "rainy", "precipitation", "temp", "temperature", "hot", "cold", "warm",
    "cool", "storm", "thunderstorm", "thunder", "lightning", "cloud", "clouds", "cloudy", "wind",
    "windy", "humidity", "humid", "chance", "risk", "forecast", "alert", "warning", "update",
    "report", "overview", "condition", "conditions", "sky", "degree", "celsius"
}

def extract_city(query: str) -> str:
    clean_q = query.strip()
    clean_q_lower = clean_q.lower()

    # Step 1: Direct match against popular Indian and global cities
    for city in sorted(POPULAR_CITIES, key=len, reverse=True):
        if re.search(r'\b' + re.escape(city) + r'\b', clean_q_lower):
            return city.title()

    # Step 2: Match prepositions: "in <City>", "me <City>", "ma <City>"
    matches = re.findall(r'\b(?:in|at|for|around|near|of|me|mein|ma|maa)\s+([A-Za-zÀ-ÿ]+(?:\s+[A-Za-zÀ-ÿ]+)?)', clean_q, flags=re.IGNORECASE)
    for m in matches:
        tokens = [w for w in re.split(r'\s+', m.strip()) if w.lower() not in WEATHER_STOPWORDS]
        if tokens:
            cand = " ".join(tokens).strip("?.!,")
            if len(cand) > 2:
                return cand.title()

    # Step 3: Filter all words against comprehensive multilingual stopwords
    words = re.findall(r'\b[A-Za-zÀ-ÿ]+\b', clean_q)
    valid_words = [w for w in words if w.lower() not in WEATHER_STOPWORDS]
    if valid_words:
        return valid_words[0].title()

    return ""

# =============================================================================
# 7. DUAL-ENGINE WEATHER FETCHER (OPENWEATHERMAP + OPEN-METEO FALLBACK)
# =============================================================================
WMO_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Severe thunderstorm with hail"
}

def fetch_weather_unified(city: str, api_key: str):
    # 1. Try OpenWeatherMap if key is provided
    if api_key and len(api_key.strip()) > 10:
        try:
            base_url = "https://api.openweathermap.org/data/2.5"
            curr_res = requests.get(f"{base_url}/weather?q={city}&appid={api_key.strip()}&units=metric", timeout=6)
            if curr_res.status_code == 200:
                current_data = curr_res.json()
                fore_res = requests.get(f"{base_url}/forecast?q={city}&appid={api_key.strip()}&units=metric", timeout=6)
                forecast_data = fore_res.json() if fore_res.status_code == 200 else None
                return "owm", current_data, forecast_data, None
        except Exception:
            pass

    # 2. Automatic Seamless Fallback: Open-Meteo (Always Free, 100% Reliable)
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=5&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=6)
        if geo_res.status_code == 200:
            geo_data = geo_res.json()
            if "results" in geo_data and len(geo_data["results"]) > 0:
                results = sorted(geo_data["results"], key=lambda r: (r.get("country_code", "").upper() == "IN", r.get("population", 0)), reverse=True)
                loc = results[0]
                lat, lon = loc["latitude"], loc["longitude"]
                resolved_city = loc.get("name", city)
                country = loc.get("country_code", loc.get("country", "")).upper()

                weather_url = (
                    f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                    f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m"
                    f"&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum"
                    f"&timezone=auto"
                )
                w_res = requests.get(weather_url, timeout=6)
                if w_res.status_code == 200:
                    w_data = w_res.json()
                    w_data["custom_city"] = resolved_city
                    w_data["custom_country"] = country
                    return "open-meteo", w_data, None, None
    except Exception as e:
        return None, None, None, str(e)

    return None, None, None, f"City not found: {city}. Please check the city spelling."

# =============================================================================
# 8. WEATHER INTELLIGENCE ANALYSIS & REASONING (WITH FULL COUNTRY NAMES)
# =============================================================================
def build_weather_analysis(query: str, engine: str, current_data: dict, forecast_data: dict, lang_code: str) -> dict:
    q_lower = query.lower()

    if engine == "open-meteo":
        city_name = current_data.get("custom_city", "City")
        country_code = current_data.get("custom_country", "")
        curr = current_data.get("current", {})
        temp = round(curr.get("temperature_2m", 0), 1)
        feels_like = round(curr.get("apparent_temperature", temp), 1)
        humidity = curr.get("relative_humidity_2m", 0)
        wind_speed = round(curr.get("wind_speed_10m", 0), 1)
        wmo_code = curr.get("weather_code", 0)
        condition = WMO_CODES.get(wmo_code, "Clear")

        has_thunderstorm = False
        has_rain = False
        rain_volume = 0.0

        daily = current_data.get("daily", {})
        daily_codes = daily.get("weather_code", [])
        daily_rain = daily.get("precipitation_sum", [])
        for c in daily_codes:
            if c in [95, 96, 99]:
                has_thunderstorm = True
            if c in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
                has_rain = True
        for r in daily_rain:
            rain_volume += r or 0.0

    else:
        city_name = current_data.get("name", "")
        country_code = current_data.get("sys", {}).get("country", "")
        temp = round(current_data.get("main", {}).get("temp", 0), 1)
        feels_like = round(current_data.get("main", {}).get("feels_like", 0), 1)
        humidity = current_data.get("main", {}).get("humidity", 0)
        wind_speed = current_data.get("wind", {}).get("speed", 0)
        condition = current_data.get("weather", [{}])[0].get("description", "Clear").title()

        has_thunderstorm = False
        has_rain = False
        rain_volume = 0.0

        if forecast_data and "list" in forecast_data:
            for item in forecast_data["list"]:
                w_info = item.get("weather", [{}])[0]
                f_main = w_info.get("main", "").lower()
                if "thunderstorm" in f_main:
                    has_thunderstorm = True
                if "rain" in f_main or "drizzle" in f_main:
                    has_rain = True
                    if "rain" in item and "3h" in item["rain"]:
                        rain_volume += item["rain"]["3h"]

    # Localize full country name (e.g. 'India' or 'ભારત' instead of 'IN')
    full_country_name = get_country_name(country_code, lang_code)
    location_label = f"{city_name} ({full_country_name})" if full_country_name else city_name

    # Query Intent 1: Thunderstorm
    if any(k in q_lower for k in ["thunderstorm", "storm", "lightning", "risk", "વાવાઝોડું", "तूफान"]):
        if has_thunderstorm:
            narrative = (
                f"Thunderstorm Alert for {location_label}: "
                f"Looking at the meteorological forecast, there is an active risk of thunderstorms with lightning and heavy showers. "
                f"Current temperature is {temp}°C with {humidity}% humidity. Please exercise caution and remain indoors during storm hours."
            )
        else:
            narrative = (
                f"Clear forecast for {location_label}: "
                f"No major risk of thunderstorms detected in the upcoming forecast. "
                f"Current skies are {condition} with a temperature of {temp}°C (feels like {feels_like}°C) and wind speeds around {wind_speed} m/s."
            )

    # Query Intent 2: Rain Prediction
    elif any(k in q_lower for k in ["rain", "rainfall", "precipitation", "વરસાદ", "बारिश"]):
        if has_rain:
            narrative = (
                f"Rain Forecast for {location_label}: "
                f"Precipitation is expected with estimated cumulative rainfall of {round(rain_volume, 1)} mm. "
                f"Current conditions are {condition} at {temp}°C with {humidity}% humidity. Remember to carry an umbrella!"
            )
        else:
            narrative = (
                f"No significant rain expected in {location_label} over the upcoming forecast period. "
                f"Skies are mostly showing {condition}. Current temperature is {temp}°C with gentle winds at {wind_speed} m/s."
            )

    # Query Intent 3: Temperature / Heat
    elif any(k in q_lower for k in ["temperature", "hot", "cold", "heat", "heatwave", "તાપમાન", "ગરમી", "ઠંડી"]):
        narrative = (
            f"Temperature report for {location_label}: "
            f"The current temperature is {temp}°C with a 'feels-like' index of {feels_like}°C. "
            f"Relative humidity is {humidity}% and sky condition is {condition}."
        )

    # General Weather Summary
    else:
        narrative = (
            f"Weather update for {location_label}: "
            f"Currently experiencing {condition}. The temperature is {temp}°C (feels like {feels_like}°C), "
            f"relative humidity stands at {humidity}%, and wind speed is {wind_speed} m/s."
        )

    return {
        "city": city_name,
        "country": full_country_name,
        "country_code": country_code,
        "temp": temp,
        "feels_like": feels_like,
        "humidity": humidity,
        "wind_speed": wind_speed,
        "condition": condition,
        "narrative": narrative
    }

# =============================================================================
# 9. SIDEBAR CONFIGURATION (ALL TYPES OF QUESTIONS)
# =============================================================================
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    secret_key = ""
    try:
        secret_key = st.secrets.get("OPENWEATHER_API_KEY", "")
    except Exception:
        secret_key = os.getenv("OPENWEATHER_API_KEY", "")

    api_key_input = st.text_input(
        "OpenWeatherMap API Key (Optional)",
        value=secret_key,
        type="password",
        help="Optional. If left blank, the app automatically uses the free global Open-Meteo satellite engine!"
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
    st.caption("Select your city below, then click any question type:")

    selected_target_city = st.text_input("Target City for Quick Questions", value="Ahmedabad")

    st.markdown("#### 🌧️ Rain & Precipitation")
    btn_rain1 = st.button(f"Will it rain tomorrow in {selected_target_city}?")
    btn_rain2 = st.button(f"Rain forecast for next 2 days in {selected_target_city}?")

    st.markdown("#### ⚡ Storm & Thunderstorm Alerts")
    btn_storm1 = st.button(f"Is {selected_target_city} at risk of thunderstorm this week?")
    btn_storm2 = st.button(f"Any severe storm or lightning alert for {selected_target_city}?")

    st.markdown("#### 🌡️ Temperature & Heatwave")
    btn_temp1 = st.button(f"Current temperature & humidity in {selected_target_city}?")
    btn_temp2 = st.button(f"Will it be very hot or cold in {selected_target_city}?")

    st.markdown("#### 📊 5-Day Complete Overview")
    btn_overview = st.button(f"5-day complete weather overview for {selected_target_city}")

prompt_query = ""
if btn_rain1:
    prompt_query = f"Will it rain tomorrow in {selected_target_city}?"
elif btn_rain2:
    prompt_query = f"Rain prediction for next 2 days in {selected_target_city}?"
elif btn_storm1:
    prompt_query = f"Is {selected_target_city} at risk of thunderstorm this week?"
elif btn_storm2:
    prompt_query = f"Any severe storm or lightning alert for {selected_target_city}?"
elif btn_temp1:
    prompt_query = f"What is the current temperature and humidity in {selected_target_city}?"
elif btn_temp2:
    prompt_query = f"Will it be very hot or cold in {selected_target_city} this week?"
elif btn_overview:
    prompt_query = f"Give me a 5-day complete weather forecast for {selected_target_city}"

# =============================================================================
# 10. MAIN APP HEADER
# =============================================================================
st.markdown("""
<div class="app-header">
    <h1 class="header-title">🌧️ Weather Chatbot</h1>
    <p class="header-subtitle">Real-time weather intelligence, rainfall prediction & voice narration in your chosen language.</p>
</div>
""", unsafe_allow_html=True)

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

# Fetch active UI labels for current language
labels = UI_LABELS.get(current_lang, UI_LABELS["en"])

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
                # Localized Metric Cards Dashboard
                if "data" in msg and msg["data"]:
                    d = msg["data"]
                    msg_lang = msg.get("lang_code", current_lang)
                    msg_labels = UI_LABELS.get(msg_lang, UI_LABELS["en"])
                    
                    loc_display = d.get("localized_loc", f"{d['city']}, {d['country']}")
                    cond_display = d.get("localized_cond", d['condition'])

                    metrics_html = (
                        '<div class="metrics-dashboard">'
                        f'<div class="metric-pill"><div class="metric-label">{msg_labels["location"]}</div><div class="metric-value" style="font-size:0.98rem;">{loc_display}</div></div>'
                        f'<div class="metric-pill"><div class="metric-label">{msg_labels["temperature"]}</div><div class="metric-value">{d["temp"]}°C</div></div>'
                        f'<div class="metric-pill"><div class="metric-label">{msg_labels["sky_condition"]}</div><div class="metric-value" style="font-size:0.95rem;">{cond_display}</div></div>'
                        f'<div class="metric-pill"><div class="metric-label">{msg_labels["humidity"]}</div><div class="metric-value">{d["humidity"]}%</div></div>'
                        f'<div class="metric-pill"><div class="metric-label">{msg_labels["wind_speed"]}</div><div class="metric-value">{d["wind_speed"]} m/s</div></div>'
                        '</div>'
                    )
                    st.markdown(metrics_html, unsafe_allow_html=True)

                st.markdown(f'<div style="font-size: 1.02rem; line-height: 1.6; color: #f1f5f9; margin-bottom: 8px;">{msg["content"]}</div>', unsafe_allow_html=True)

                if msg.get("audio"):
                    audio_html = (
                        '<div class="audio-player-card">'
                        '<div class="audio-header">'
                        f'<span>🔊 {msg_labels["spoken_narration"]}</span>'
                        f'<span class="audio-badge">{msg.get("lang_label", "Voice")}</span>'
                        '</div>'
                        '</div>'
                    )
                    st.markdown(audio_html, unsafe_allow_html=True)
                    st.audio(msg["audio"], format="audio/mp3")

# =============================================================================
# 11. CHAT INPUT & EXECUTION PIPELINE
# =============================================================================
user_input = st.chat_input("Ask any weather question with city name (e.g. Will it rain in Ahmedabad next 2 days?)...")

active_input = prompt_query if prompt_query else user_input

if active_input:
    st.session_state.chat_messages.append({"role": "user", "content": active_input})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(active_input)

    city_name = extract_city(active_input)
    if not city_name:
        city_name = selected_target_city if selected_target_city else "Ahmedabad"

    with st.spinner(f"Analyzing atmospheric patterns for {city_name}..."):
        engine, current_data, forecast_data, fetch_err = fetch_weather_unified(city_name, api_key_input)

    if fetch_err or not current_data:
        err = f"City not found: {city_name}. Please verify city spelling and try again!"
        trans_err = translate_to_language(err, current_lang)
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(f'<div class="status-card-warning">⚠️ {trans_err}</div>', unsafe_allow_html=True)
        st.session_state.chat_messages.append({"role": "assistant", "content": trans_err, "is_error": True})
        st.stop()

    # Build Weather Analysis with full localized country name
    analysis = build_weather_analysis(active_input, engine, current_data, forecast_data, current_lang)

    # Translate narrative to selected language
    with st.spinner(f"Translating response into {selected_lang_name}..."):
        translated_text = translate_to_language(analysis["narrative"], current_lang)

    # Localize Card Values to the selected language (City, Country, Sky Condition)
    localized_city = translate_to_language(analysis["city"], current_lang)
    country_full = analysis["country"]
    if country_full:
        localized_loc = f"{localized_city} ({country_full})"
    else:
        localized_loc = localized_city
    localized_cond = translate_to_language(analysis["condition"], current_lang)

    analysis["localized_loc"] = localized_loc
    analysis["localized_cond"] = localized_cond

    # Generate Voice Speech
    audio_data = None
    if enable_voice:
        with st.spinner(f"Synthesizing voice audio in {selected_lang_name}..."):
            audio_data = generate_voice_audio(translated_text, current_lang)

    # Display Assistant Response
    with st.chat_message("assistant", avatar="🤖"):
        live_metrics_html = (
            '<div class="metrics-dashboard">'
            f'<div class="metric-pill"><div class="metric-label">{labels["location"]}</div><div class="metric-value" style="font-size:0.98rem;">{localized_loc}</div></div>'
            f'<div class="metric-pill"><div class="metric-label">{labels["temperature"]}</div><div class="metric-value">{analysis["temp"]}°C</div></div>'
            f'<div class="metric-pill"><div class="metric-label">{labels["sky_condition"]}</div><div class="metric-value" style="font-size:0.95rem;">{localized_cond}</div></div>'
            f'<div class="metric-pill"><div class="metric-label">{labels["humidity"]}</div><div class="metric-value">{analysis["humidity"]}%</div></div>'
            f'<div class="metric-pill"><div class="metric-label">{labels["wind_speed"]}</div><div class="metric-value">{analysis["wind_speed"]} m/s</div></div>'
            '</div>'
        )
        st.markdown(live_metrics_html, unsafe_allow_html=True)

        st.markdown(f'<div style="font-size: 1.02rem; line-height: 1.6; color: #f1f5f9; margin-bottom: 8px;">{translated_text}</div>', unsafe_allow_html=True)

        if audio_data:
            live_audio_html = (
                '<div class="audio-player-card">'
                '<div class="audio-header">'
                f'<span>🔊 {labels["spoken_narration"]}</span>'
                f'<span class="audio-badge">{selected_lang_name}</span>'
                '</div>'
                '</div>'
            )
            st.markdown(live_audio_html, unsafe_allow_html=True)
            st.audio(audio_data, format="audio/mp3")

    st.session_state.chat_messages.append({
        "role": "assistant",
        "content": translated_text,
        "data": analysis,
        "audio": audio_data,
        "lang_label": selected_lang_name,
        "lang_code": current_lang,
        "is_error": False
    })
