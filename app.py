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

    div.block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3.5rem !important;
        max-width: 950px !important;
        margin: 0 auto !important;
    }

    [data-testid="stSidebar"] {
        background-color: #070c17 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.06) !important;
    }
    [data-testid="stSidebar"] div.block-container {
        padding-top: 1.2rem !important;
        padding-left: 1.1rem !important;
        padding-right: 1.1rem !important;
    }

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

    .stChatMessage {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 15px !important;
        padding: 15px 18px !important;
        margin-bottom: 12px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25) !important;
        backdrop-filter: blur(10px) !important;
    }

    /* Balanced 5-column grid for cards */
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

    .audio-player-card {
        background: linear-gradient(135deg, rgba(14, 26, 49, 0.9) 0%, rgba(9, 17, 34, 0.9) 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 12px;
        padding: 10px 14px;
        margin-top: 14px;
        margin-bottom: 12px !important;
    }
    .audio-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.85rem;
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
    [data-testid="stAudio"] {
        margin-top: 8px !important;
        margin-bottom: 10px !important;
    }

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

    /* Distinct Beautiful Separate Cards for Each Date */
    .forecast-cards-container {
        display: flex;
        flex-direction: column;
        gap: 12px;
        margin: 14px 0 10px 0;
    }
    .forecast-day-card {
        background: rgba(15, 23, 42, 0.88);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
        transition: transform 0.15s ease, border-color 0.15s ease;
    }
    .forecast-day-card:hover {
        border-color: rgba(56, 189, 248, 0.5);
        transform: translateY(-2px);
    }
    .forecast-day-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        padding-bottom: 8px;
        margin-bottom: 10px;
    }
    .day-badge {
        background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
        color: #ffffff !important;
        font-weight: 700;
        font-size: 0.82rem;
        padding: 4px 12px;
        border-radius: 20px;
        letter-spacing: 0.5px;
    }
    .date-badge {
        color: #38bdf8;
        font-weight: 600;
        font-size: 0.95rem;
        font-family: 'JetBrains Mono', monospace;
    }
    .forecast-metrics-row {
        display: flex;
        flex-wrap: wrap;
        gap: 16px;
        margin-bottom: 8px;
        font-size: 0.95rem;
        color: #e2e8f0;
    }
    .forecast-metric {
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .f-lbl {
        color: #94a3b8;
        font-size: 0.86rem;
    }
    .f-val {
        color: #f8fafc;
        font-weight: 600;
    }
    .time-slots-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 8px;
        margin-top: 10px;
        padding-top: 10px;
        border-top: 1px dashed rgba(255, 255, 255, 0.08);
    }
    @media (max-width: 768px) {
        .time-slots-grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }
    .time-slot-pill {
        background: rgba(30, 41, 59, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 8px;
        padding: 6px 8px;
        font-size: 0.8rem;
        color: #cbd5e1;
        text-align: center;
        line-height: 1.4;
    }

    /* User Preferred Sleek Prediction Timeline Card & Rows */
    .prediction-container {
        background: rgba(10, 19, 38, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 14px;
        padding: 16px 20px;
        margin: 10px 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
        backdrop-filter: blur(8px);
    }
    .prediction-header {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.25rem;
        font-weight: 700;
        color: #38bdf8;
        padding-bottom: 12px;
        margin-bottom: 14px;
        border-bottom: 1px solid rgba(56, 189, 248, 0.18);
    }
    .prediction-rows-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
        max-height: 520px;
        overflow-y: auto;
        padding-right: 4px;
    }
    .prediction-rows-list::-webkit-scrollbar {
        width: 6px;
    }
    .prediction-rows-list::-webkit-scrollbar-thumb {
        background: rgba(56, 189, 248, 0.3);
        border-radius: 4px;
    }
    .prediction-row {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(56, 189, 248, 0.16);
        border-radius: 10px;
        padding: 10px 18px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        transition: all 0.2s ease;
    }
    .prediction-row:hover {
        background: rgba(26, 41, 71, 0.85);
        border-color: rgba(56, 189, 248, 0.45);
        transform: translateX(2px);
    }
    .pred-time-col {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #cbd5e1;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.88rem;
        min-width: 200px;
    }
    .pred-temp-col {
        font-weight: 700;
        color: #ffffff;
        font-size: 1.05rem;
        font-family: 'JetBrains Mono', monospace;
        min-width: 85px;
    }
    .pred-cond-col {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #e2e8f0;
        font-size: 0.92rem;
        flex: 1;
    }
    .pred-precip-col {
        color: #94a3b8;
        font-size: 0.95rem;
        text-align: right;
        min-width: 45px;
    }
    @media (max-width: 640px) {
        .prediction-row {
            flex-wrap: wrap;
            gap: 6px;
            padding: 8px 12px;
        }
        .pred-time-col {
            min-width: 140px;
            font-size: 0.8rem;
        }
        .pred-temp-col {
            min-width: 60px;
            font-size: 0.95rem;
        }
        .pred-cond-col {
            font-size: 0.85rem;
        }
    }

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
# 3. MULTILINGUAL SUPPORT & NUMBER SCRIPT LOCALIZATION
# =============================================================================
LANGUAGES = {
    "English": {"code": "en", "native": "English", "flag": "🇬🇧"},
    "Gujarati": {"code": "gu", "native": "ગુજરાતી", "flag": "🇮🇳"},
    "Hindi": {"code": "hi", "native": "हिंदी", "flag": "🇮🇳"},
    "French": {"code": "fr", "native": "Français", "flag": "🇫🇷"},
    "Spanish": {"code": "es", "native": "Español", "flag": "🇪🇸"}
}

UI_LABELS = {
    "en": {
        "location": "Location",
        "temperature": "Temperature",
        "sky_condition": "Sky Condition",
        "humidity": "Humidity",
        "wind_speed": "Wind Speed",
        "spoken_narration": "Spoken Narration",
        "day": "Day",
        "high": "High",
        "low": "Low",
        "rain_chance": "Rain Chance",
        "morning": "Morning",
        "afternoon": "Afternoon",
        "evening": "Evening",
        "night": "Night",
        "summary": "Summary",
        "forecast_heading": "{city}: {n}-Day Date & Time Weather Forecast"
    },
    "gu": {
        "location": "સ્થળ",
        "temperature": "તાપમાન",
        "sky_condition": "આકાશની સ્થિતિ",
        "humidity": "ભેજ",
        "wind_speed": "પવનની ગતિ",
        "spoken_narration": "ગુજરાતી અવાજ",
        "day": "દિવસ",
        "high": "મહત્તમ",
        "low": "લઘુત્તમ",
        "rain_chance": "વરસાદની શક્યતા",
        "morning": "સવાર",
        "afternoon": "બપોર",
        "evening": "સાંજ",
        "night": "રાત",
        "summary": "સારાંશ",
        "forecast_heading": "{city} માટે {n} દિવસનું તારીખ અને સમયવાર પૂર્વાનુમાન"
    },
    "hi": {
        "location": "स्थान",
        "temperature": "तापमान",
        "sky_condition": "आसमान की स्थिति",
        "humidity": "नमी",
        "wind_speed": "हवा की गति",
        "spoken_narration": "हिंदी आवाज",
        "day": "दिन",
        "high": "अधिकतम",
        "low": "न्यूनतम",
        "rain_chance": "बारिश की संभावना",
        "morning": "सुबह",
        "afternoon": "दोपहर",
        "evening": "शाम",
        "night": "रात",
        "summary": "सारांश",
        "forecast_heading": "{city} के लिए {n} दिनों का तिथि और समयवार पूर्वानुमान"
    },
    "fr": {
        "location": "Lieu",
        "temperature": "Température",
        "sky_condition": "Conditions météo",
        "humidity": "Humidité",
        "wind_speed": "Vitesse du vent",
        "spoken_narration": "Voix française",
        "day": "Jour",
        "high": "Max",
        "low": "Min",
        "rain_chance": "Pluie",
        "morning": "Matin",
        "afternoon": "Après-midi",
        "evening": "Soir",
        "night": "Nuit",
        "summary": "Résumé",
        "forecast_heading": "Prévisions sur {n} jours pour {city}"
    },
    "es": {
        "location": "Ubicación",
        "temperature": "Temperatura",
        "sky_condition": "Estado del cielo",
        "humidity": "Humedad",
        "wind_speed": "Velocidad del viento",
        "spoken_narration": "Voz en español",
        "day": "Día",
        "high": "Máx",
        "low": "Mín",
        "rain_chance": "Lluvia",
        "morning": "Mañana",
        "afternoon": "Tarde",
        "evening": "Tarde-noche",
        "night": "Noche",
        "summary": "Resumen",
        "forecast_heading": "Pronóstico de {n} días para {city}"
    }
}

WEEKDAYS = {
    "Monday": {"gu": "સોમવાર", "hi": "सोमवार", "en": "Monday", "fr": "Lundi", "es": "Lunes"},
    "Tuesday": {"gu": "મંગળવાર", "hi": "मंगलवार", "en": "Tuesday", "fr": "Mardi", "es": "Martes"},
    "Wednesday": {"gu": "બુધવાર", "hi": "बुधवार", "en": "Wednesday", "fr": "Mercredi", "es": "Miércoles"},
    "Thursday": {"gu": "ગુરુવાર", "hi": "गुरुवार", "en": "Thursday", "fr": "Jeudi", "es": "Jueves"},
    "Friday": {"gu": "શુક્રવાર", "hi": "शुक्रवार", "en": "Friday", "fr": "Vendredi", "es": "Viernes"},
    "Saturday": {"gu": "શનિવાર", "hi": "शनिवार", "en": "Saturday", "fr": "Samedi", "es": "Sábado"},
    "Sunday": {"gu": "રવિવાર", "hi": "रविवार", "en": "Sunday", "fr": "Dimanche", "es": "Domingo"}
}

CONDITION_TRANSLATIONS = {
    "clear": {"gu": "સ્વચ્છ આકાશ", "hi": "साफ आकाश", "en": "Clear Sky", "fr": "Ciel dégagé", "es": "Cielo despejado"},
    "clear sky": {"gu": "સ્વચ્છ આકાશ", "hi": "साफ आकाश", "en": "Clear Sky", "fr": "Ciel dégagé", "es": "Cielo despejado"},
    "mainly clear": {"gu": "મોટાભાગે સ્વચ્છ", "hi": "मुख्यतः साफ", "en": "Mainly Clear", "fr": "Généralement dégagé", "es": "Mayormente despejado"},
    "partly cloudy": {"gu": "આંશિક વાદળછાયું", "hi": "आंशिक बादल", "en": "Partly Cloudy", "fr": "Partiellement nuageux", "es": "Parcialmente nublado"},
    "overcast": {"gu": "સંપૂર્ણ વાદળછાયું", "hi": "घने बादल", "en": "Overcast", "fr": "Couvert", "es": "Nublado"},
    "overcast clouds": {"gu": "સંપૂર્ણ વાદળછાયું", "hi": "घने बादल", "en": "Overcast Clouds", "fr": "Nuages couverts", "es": "Nubosidad cubierta"},
    "scattered clouds": {"gu": "છૂટાછવાયા વાદળો", "hi": "बिखरे बादल", "en": "Scattered Clouds", "fr": "Nuages épars", "es": "Nubes dispersas"},
    "broken clouds": {"gu": "વાદળછાયું વાતાવરણ", "hi": "खंडित बादल", "en": "Broken Clouds", "fr": "Nuages fragmentés", "es": "Nubes rotas"},
    "few clouds": {"gu": "થોડા વાદળો", "hi": "हल्के बादल", "en": "Few Clouds", "fr": "Quelques nuages", "es": "Pocas nubes"},
    "fog": {"gu": "ગાઢ ધુમ્મસ", "hi": "कोहरा", "en": "Fog", "fr": "Brouillard", "es": "Niebla"},
    "foggy": {"gu": "ધુમ્મસભર્યું", "hi": "कोहरा", "en": "Foggy", "fr": "Brumeux", "es": "Neblinoso"},
    "smoke": {"gu": "ધુમાડો", "hi": "धुआं", "en": "Smoke", "fr": "Fumée", "es": "Humo"},
    "haze": {"gu": "ઝાકળ / ધુમ્મસ", "hi": "धुंध", "en": "Haze", "fr": "Brume", "es": "Calina"},
    "mist": {"gu": "ઝાકળ", "hi": "कोहरा", "en": "Mist", "fr": "Brume", "es": "Neblina"},
    "drizzle": {"gu": "ઝરમર વરસાદ", "hi": "बूंदाबांदी", "en": "Drizzle", "fr": "Bruine", "es": "Llovizna"},
    "light drizzle": {"gu": "ઝરમર વરસાદ", "hi": "हल्की बूंदाबांदी", "en": "Light Drizzle", "fr": "Bruine légère", "es": "Llovizna ligera"},
    "moderate drizzle": {"gu": "મધ્યમ ઝરમર", "hi": "मध्यम बूंदाबांदी", "en": "Moderate Drizzle", "fr": "Bruine modérée", "es": "Llovizna moderada"},
    "dense drizzle": {"gu": "તીવ્ર ઝરમર", "hi": "तीव्र बूंदाबांदी", "en": "Dense Drizzle", "fr": "Bruine dense", "es": "Llovizna densa"},
    "light rain": {"gu": "હળવો વરસાદ", "hi": "हल्की बारिश", "en": "Light Rain", "fr": "Pluie légère", "es": "Lluvia ligera"},
    "slight rain": {"gu": "હળવો વરસાદ", "hi": "हल्की बारिश", "en": "Slight Rain", "fr": "Pluie faible", "es": "Lluvia ligera"},
    "moderate rain": {"gu": "મધ્યમ વરસાદ", "hi": "मध्यम बारिश", "en": "Moderate Rain", "fr": "Pluie modérée", "es": "Lluvia moderada"},
    "heavy rain": {"gu": "ભારે વરસાદ", "hi": "भारी बारिश", "en": "Heavy Rain", "fr": "Forte pluie", "es": "Lluvia fuerte"},
    "rain": {"gu": "વરસાદ", "hi": "बारिश", "en": "Rain", "fr": "Pluie", "es": "Lluvia"},
    "slight rain showers": {"gu": "વરસાદી ઝાપટાં", "hi": "हल्की बौछारें", "en": "Rain Showers", "fr": "Averses", "es": "Chubascos"},
    "moderate rain showers": {"gu": "મધ્યમ વરસાદી ઝાપટાં", "hi": "मध्यम बौछारें", "en": "Moderate Showers", "fr": "Averses modérées", "es": "Chubascos moderados"},
    "violent rain showers": {"gu": "તીવ્ર વરસાદી ઝાપટાં", "hi": "तीव्र बौछारें", "en": "Violent Showers", "fr": "Fortes averses", "es": "Chubascos violentos"},
    "thunderstorm": {"gu": "ગાજવીજ સાથે તોફાન", "hi": "तूफान और आंधी", "en": "Thunderstorm", "fr": "Orage", "es": "Tormenta eléctrica"},
    "thunderstorm with hail": {"gu": "કરા સાથે વાવાઝોડું", "hi": "ओलों के साथ तूफान", "en": "Thunderstorm with Hail", "fr": "Orage de grêle", "es": "Tormenta con granizo"},
    "severe thunderstorm with hail": {"gu": "તીવ્ર વાવાઝોડું અને કરા", "hi": "भीषण तूफान और ओले", "en": "Severe Thunderstorm", "fr": "Orage violent", "es": "Tormenta severa"},
    "snow": {"gu": "બરફવર્ષા", "hi": "बर्फबारी", "en": "Snow", "fr": "Neige", "es": "Nieve"},
}

def localize_condition(cond_str: str, lang_code: str) -> str:
    if not cond_str or lang_code == "en":
        return cond_str.title() if cond_str else ""
    c_clean = cond_str.lower().strip()
    if c_clean in CONDITION_TRANSLATIONS:
        return CONDITION_TRANSLATIONS[c_clean].get(lang_code, cond_str)
    for k, v in CONDITION_TRANSLATIONS.items():
        if k in c_clean or c_clean in k:
            return v.get(lang_code, cond_str)
    return cond_str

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

# Complete digit localization: Gujarati (૦-૯), Hindi (०-९)
GUJARATI_DIGITS = str.maketrans("0123456789", "૦૧૨૩૪૫૬૭૮૯")
HINDI_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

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

        # Keep speech narration snappy (max 400 chars) for fast synthesis
        if len(clean) > 400:
            end_idx = max(clean[:400].rfind('.'), clean[:400].rfind('।'), clean[:400].rfind('?'))
            if end_idx > 150:
                clean = clean[:end_idx + 1]
            else:
                clean = clean[:400]

        tts = gTTS(text=clean, lang=lang_code, slow=False)
        audio_stream = io.BytesIO()
        tts.write_to_fp(audio_stream)
        audio_stream.seek(0)
        return audio_stream.getvalue()
    except Exception:
        return None

# =============================================================================
# 6. COMPREHENSIVE CITY EXTRACTION ENGINE
# =============================================================================
POPULAR_CITIES = {
    "ahmedabad", "amdavad", "rajkot", "surat", "vadodara", "baroda", "gandhinagar",
    "bhavnagar", "jamnagar", "junagadh", "anand", "nadiad", "morbi", "surendranagar",
    "bharuch", "porbandar", "gandhidham", "bhuj", "navsari", "valsad", "vapi",
    "mehsana", "patan", "palanpur", "godhra", "himatnagar", "amreli", "botad",
    "veraval", "somnath", "dwarka", "ankleshwar", "deesa", "modasa", "gondal",
    "jetpur", "dhoraji", "keshod", "una", "mandvi", "mundra", "khambhat",
    
    "mumbai", "delhi", "new delhi", "bengaluru", "bangalore", "chennai", "kolkata",
    "hyderabad", "pune", "jaipur", "lucknow", "kanpur", "nagpur", "indore",
    "bhopal", "patna", "chandigarh", "coimbatore", "kochi", "cochin", "thiruvananthapuram",
    "trivandrum", "visakhapatnam", "vizag", "varanasi", "banaras", "kashi", "agra",
    "amritsar", "jodhpur", "udaipur", "shimla", "manali", "dehradun", "rishikesh",
    "haridwar", "srinagar", "jammu", "guwahati", "goa", "panaji", "mangalore",
    "mysore", "mysuru", "ranchi", "raipur", "bhubaneswar", "cuttack", "jamshedpur",
    
    "london", "paris", "new york", "dubai", "singapore", "tokyo", "sydney",
    "melbourne", "toronto", "vancouver", "berlin", "rome", "madrid", "barcelona",
    "moscow", "beijing", "shanghai", "hong kong", "bangkok", "kuala lumpur",
    "los angeles", "chicago", "san francisco", "miami", "doha", "abu dhabi", "riyadh"
}

WEATHER_STOPWORDS = {
    "kya", "kaha", "kahan", "kab", "kaise", "kaisa", "kaisi", "kaise", "kitna", "kitni", "kitne",
    "kyun", "kyu", "kisko", "kise", "kon", "kaun", "kiska", "kiski", "kiske",
    "me", "mein", "par", "se", "ko", "ka", "ki", "ke", "hai", "hain", "tha", "thi", "the", "hoga",
    "hogi", "honge", "hote", "hoti", "hona", "rahega", "rahegi", "rahenge", "padega", "padegi",
    "batao", "bataiye", "bata", "bolo", "dekho", "aaj", "kal", "parso", "ab", "abhi",
    "baarish", "barish", "barsat", "mausam", "tapman", "hava", "hawa", "dhoop", "thand", "thandi",
    "garmi", "toofan", "tufan", "aandhi", "bijli",
    
    "shu", "su", "kya", "kyaare", "kyare", "kevu", "kevo", "keva", "kevi", "ketlu", "ketla", "ketli",
    "kem", "kone", "konu", "koni", "kona", "thashe", "thase", "hashe", "hase", "padse", "padashe",
    "batav", "batavo", "aavse", "aavashe", "jo", "jovo", "rehse", "rehase", "chhe", "che", "hato",
    "hati", "hata", "hatu", "ma", "maa", "man", "athi", "par", "nu", "ni", "na", "no", "ne",
    "aaje", "kaale", "kale", "paramdivse", "havaman", "varsad", "tapman", "pavan", "tadko",
    "thandi", "garmi", "vavazodu", "vavadodu", "vijli", "divas", "divaso", "details", "aapo",
    "vishe", "mangu", "karo", "settings", "bhavishya", "aagahi", "agahi", "wise", "vise",
    "date", "time", "game", "etla", "puchhu", "aapse", "prediction", "hourly",
    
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

    for city in sorted(POPULAR_CITIES, key=len, reverse=True):
        if re.search(r'\b' + re.escape(city) + r'\b', clean_q_lower):
            return city.title()

    matches = re.findall(r'\b(?:in|at|for|around|near|of|me|mein|ma|maa)\s+([A-Za-zÀ-ÿ]+(?:\s+[A-Za-zÀ-ÿ]+)?)', clean_q, flags=re.IGNORECASE)
    for m in matches:
        tokens = [w for w in re.split(r'\s+', m.strip()) if w.lower() not in WEATHER_STOPWORDS]
        if tokens:
            cand = " ".join(tokens).strip("?.!,")
            if len(cand) > 2:
                return cand.title()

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

# Guaranteed offline city coordinate lookup cache (100% immune to geocoding latency/blocks)
CITY_COORDINATES_CACHE = {
    "ahmedabad": (23.0225, 72.5714, "Ahmedabad", "IN"),
    "amdavad": (23.0225, 72.5714, "Ahmedabad", "IN"),
    "અમદાવાદ": (23.0225, 72.5714, "Ahmedabad", "IN"),
    "अहमदाबाद": (23.0225, 72.5714, "Ahmedabad", "IN"),
    "surat": (21.1702, 72.8311, "Surat", "IN"),
    "સુરત": (21.1702, 72.8311, "Surat", "IN"),
    "सूरत": (21.1702, 72.8311, "Surat", "IN"),
    "rajkot": (22.3039, 70.8022, "Rajkot", "IN"),
    "રાજકોટ": (22.3039, 70.8022, "Rajkot", "IN"),
    "राजकोट": (22.3039, 70.8022, "Rajkot", "IN"),
    "vadodara": (22.3072, 73.1812, "Vadodara", "IN"),
    "baroda": (22.3072, 73.1812, "Vadodara", "IN"),
    "વડોદરા": (22.3072, 73.1812, "Vadodara", "IN"),
    "वडोदरा": (22.3072, 73.1812, "Vadodara", "IN"),
    "gandhinagar": (23.2156, 72.6369, "Gandhinagar", "IN"),
    "ગાંધીનગર": (23.2156, 72.6369, "Gandhinagar", "IN"),
    "गांधीनगर": (23.2156, 72.6369, "Gandhinagar", "IN"),
    "bhavnagar": (21.7645, 72.1519, "Bhavnagar", "IN"),
    "ભાવનગર": (21.7645, 72.1519, "Bhavnagar", "IN"),
    "jamnagar": (22.4707, 70.0577, "Jamnagar", "IN"),
    "જામનગર": (22.4707, 70.0577, "Jamnagar", "IN"),
    "junagadh": (21.5222, 70.4579, "Junagadh", "IN"),
    "જૂનાગઢ": (21.5222, 70.4579, "Junagadh", "IN"),
    "anand": (22.5645, 72.9289, "Anand", "IN"),
    "આણંદ": (22.5645, 72.9289, "Anand", "IN"),
    "mumbai": (19.0760, 72.8777, "Mumbai", "IN"),
    "મુંબઈ": (19.0760, 72.8777, "Mumbai", "IN"),
    "मुंबई": (19.0760, 72.8777, "Mumbai", "IN"),
    "delhi": (28.6139, 77.2090, "Delhi", "IN"),
    "new delhi": (28.6139, 77.2090, "New Delhi", "IN"),
    "દિલ્હી": (28.6139, 77.2090, "Delhi", "IN"),
    "दिल्ली": (28.6139, 77.2090, "Delhi", "IN"),
    "bengaluru": (12.9716, 77.5946, "Bengaluru", "IN"),
    "bangalore": (12.9716, 77.5946, "Bengaluru", "IN"),
    "chennai": (13.0827, 80.2707, "Chennai", "IN"),
    "kolkata": (22.5726, 88.3639, "Kolkata", "IN"),
    "hyderabad": (17.3850, 78.4867, "Hyderabad", "IN"),
    "pune": (18.5204, 73.8567, "Pune", "IN"),
    "jaipur": (26.9124, 75.7873, "Jaipur", "IN"),
    "paris": (48.8566, 2.3522, "Paris", "FR"),
    "london": (51.5074, -0.1278, "London", "GB"),
    "new york": (40.7128, -74.0060, "New York", "US"),
    "dubai": (25.2048, 55.2708, "Dubai", "AE"),
    "tokyo": (35.6762, 139.6503, "Tokyo", "JP"),
    "singapore": (1.3521, 103.8198, "Singapore", "SG"),
}

def fetch_weather_unified(city: str, api_key: str):
    clean_city = city.strip()
    city_lower = clean_city.lower()
    
    # 1. Try OpenWeatherMap if key is provided
    if api_key and len(api_key.strip()) > 10:
        try:
            base_url = "https://api.openweathermap.org/data/2.5"
            curr_res = requests.get(f"{base_url}/weather?q={urllib.parse.quote(clean_city)}&appid={api_key.strip()}&units=metric", timeout=8)
            if curr_res.status_code == 200:
                current_data = curr_res.json()
                fore_res = requests.get(f"{base_url}/forecast?q={urllib.parse.quote(clean_city)}&appid={api_key.strip()}&units=metric", timeout=8)
                forecast_data = fore_res.json() if fore_res.status_code == 200 else None
                return "owm", current_data, forecast_data, None
        except Exception:
            pass

    # 2. Open-Meteo Engine with Instant Coordinates Cache
    lat, lon, resolved_city, country = None, None, clean_city.title(), "IN"
    if city_lower in CITY_COORDINATES_CACHE:
        lat, lon, resolved_city, country = CITY_COORDINATES_CACHE[city_lower]
    else:
        # Dynamic Geocoding API lookup
        try:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(clean_city)}&count=5&language=en&format=json"
            headers = {"User-Agent": "WeatherChatbot/2.0"}
            geo_res = requests.get(geo_url, headers=headers, timeout=8)
            if geo_res.status_code == 200:
                geo_data = geo_res.json()
                if "results" in geo_data and len(geo_data["results"]) > 0:
                    results = sorted(geo_data["results"], key=lambda r: (r.get("country_code", "").upper() == "IN", r.get("population", 0)), reverse=True)
                    loc = results[0]
                    lat, lon = loc["latitude"], loc["longitude"]
                    resolved_city = loc.get("name", clean_city.title())
                    country = loc.get("country_code", loc.get("country", "")).upper()
        except Exception:
            pass

    if lat is not None and lon is not None:
        try:
            weather_url = (
                f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m"
                f"&hourly=temperature_2m,relative_humidity_2m,precipitation_probability,precipitation,weather_code,wind_speed_10m"
                f"&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"
                f"&forecast_days=16"
                f"&timezone=auto"
            )
            headers = {"User-Agent": "WeatherChatbot/2.0"}
            w_res = requests.get(weather_url, headers=headers, timeout=8)
            if w_res.status_code == 200:
                w_data = w_res.json()
                w_data["custom_city"] = resolved_city
                w_data["custom_country"] = country
                return "open-meteo", w_data, None, None
        except Exception as e:
            return None, None, None, str(e)

    return None, None, None, f"City not found: {city}. Please check the city spelling."

# =============================================================================
# 8. DYNAMIC DURATION & TIME-SLOT EXTRACTION ENGINE
# Extracts any requested number of days (1-16) and detailed hourly time slots!
# =============================================================================
def extract_requested_days(query: str) -> tuple:
    q_lower = query.lower()
    
    is_timewise = any(k in q_lower for k in [
        "time", "time wise", "time-wise", "timewise", "hour", "hourly", "clock",
        "સમય", "સમયવાર", "કલાક", "કલાકવાર", "સમય અનુસાર",
        "समय", "समयवार", "घंटे", "घंटेवार", "समय अनुसार"
    ])

    # 1. Match digits 1-16
    m_num = re.search(r'\b([1-9]|1[0-6])\s*(?:-|–|\s)?\s*(?:day|days|divas|divaso|din|dino|દિવસે?|દિવસો?|दिनो?|दिन)\b', q_lower)
    if m_num:
        return int(m_num.group(1)), is_timewise

    # 2. Match Gujarati digits ૧-૧૬
    m_gu = re.search(r'([૧૨૩૪૫૬૭૮૯]|૧[૦૧૨૩૪૫૬])\s*(?:-|–|\s)?\s*(?:day|days|divas|divaso|din|dino|દિવસે?|દિવસો?|दिनो?|दिन)', q_lower)
    if m_gu:
        gu_map = str.maketrans("૧૨૩૪૫૬૭૮૯૦", "1234567890")
        return int(m_gu.group(1).translate(gu_map)), is_timewise

    # 3. Match Devanagari digits १-१६
    m_hi = re.search(r'([१२३४५६७८९]|१[०१२३४५६])\s*(?:-|–|\s)?\s*(?:day|days|divas|divaso|din|dino|દિવસે?|દિવસો?|दिनो?|दिन)', q_lower)
    if m_hi:
        hi_map = str.maketrans("१२३४५६७८९०", "1234567890")
        return int(m_hi.group(1).translate(hi_map)), is_timewise

    # 4. Word numbers
    word_map = {
        "one": 1, "ek": 1, "એક": 1, "एक": 1,
        "two": 2, "be": 2, "do": 2, "બે": 2, "दो": 2,
        "three": 3, "tran": 3, "teen": 3, "ત્રણ": 3, "तीन": 3,
        "four": 4, "char": 4, "ચાર": 4, "चार": 4,
        "five": 5, "panch": 5, "પાંચ": 5, "पांच": 5,
        "six": 6, "chha": 6, "છ": 6, "छह": 6,
        "seven": 7, "sat": 7, "saat": 7, "સાત": 7, "सात": 7,
        "eight": 8, "aath": 8, "આઠ": 8, "आठ": 8,
        "nine": 9, "nav": 9, "નવ": 9, "नौ": 9,
        "ten": 10, "das": 10, "દસ": 10, "दस": 10,
        "week": 7, "athvadiyu": 7, "અઠવાડિયું": 7, "हफ्ता": 7, "સાપ્તાહિક": 7,
        "fortnight": 14, "two weeks": 14, "બે અઠવાડિયા": 14
    }
    for word, num in word_map.items():
        if re.search(r'\b' + re.escape(word) + r'\b', q_lower):
            return num, is_timewise

    # 5. Tomorrow
    if any(k in q_lower for k in ["tomorrow", "kaale", "kale", "kal", "આવતીકાલ", "કાલે", "कल"]):
        return 1, True

    # 6. Today
    if any(k in q_lower for k in ["today", "aaje", "aaj", "આજે", "आज"]):
        return 1, True

    return 5, is_timewise


def extract_time_slots_for_date(target_date: str, engine: str, current_data: dict, forecast_data: dict) -> dict:
    slots = {}
    if engine == "open-meteo":
        hourly = current_data.get("hourly", {})
        h_times = hourly.get("time", [])
        h_temps = hourly.get("temperature_2m", [])
        h_codes = hourly.get("weather_code", [])
        h_probs = hourly.get("precipitation_probability", [])
        
        for idx, t_str in enumerate(h_times):
            if t_str.startswith(target_date):
                hour_part = t_str.split("T")[-1]
                hour = int(hour_part.split(":")[0])
                c_temp = round(h_temps[idx], 1) if idx < len(h_temps) else 0
                c_code = h_codes[idx] if idx < len(h_codes) else 0
                c_cond = WMO_CODES.get(c_code, "Clear")
                c_prob = h_probs[idx] if idx < len(h_probs) and h_probs[idx] is not None else 0
                
                if hour in [6, 7, 8, 9] and "morning" not in slots:
                    slots["morning"] = {"time": f"{hour:02d}:00", "temp": c_temp, "cond": c_cond, "prob": c_prob}
                elif hour in [12, 13, 14, 15] and "afternoon" not in slots:
                    slots["afternoon"] = {"time": f"{hour:02d}:00", "temp": c_temp, "cond": c_cond, "prob": c_prob}
                elif hour in [17, 18, 19] and "evening" not in slots:
                    slots["evening"] = {"time": f"{hour:02d}:00", "temp": c_temp, "cond": c_cond, "prob": c_prob}
                elif hour in [20, 21, 22, 23] and "night" not in slots:
                    slots["night"] = {"time": f"{hour:02d}:00", "temp": c_temp, "cond": c_cond, "prob": c_prob}
                    
    elif forecast_data and "list" in forecast_data:
        for item in forecast_data["list"]:
            dt_txt = item.get("dt_txt", "")
            if dt_txt.startswith(target_date):
                hour_str = dt_txt.split(" ")[-1][:5]
                hour = int(hour_str.split(":")[0])
                c_temp = round(item.get("main", {}).get("temp", 0), 1)
                c_cond = item.get("weather", [{}])[0].get("description", "Clear").title()
                c_prob = int(item.get("pop", 0) * 100)
                
                if hour in [6, 9] and "morning" not in slots:
                    slots["morning"] = {"time": hour_str, "temp": c_temp, "cond": c_cond, "prob": c_prob}
                elif hour in [12, 15] and "afternoon" not in slots:
                    slots["afternoon"] = {"time": hour_str, "temp": c_temp, "cond": c_cond, "prob": c_prob}
                elif hour in [18] and "evening" not in slots:
                    slots["evening"] = {"time": hour_str, "temp": c_temp, "cond": c_cond, "prob": c_prob}
                elif hour in [21, 0] and "night" not in slots:
                    slots["night"] = {"time": hour_str, "temp": c_temp, "cond": c_cond, "prob": c_prob}
                    
    return slots

# =============================================================================
# 9. USER-PREFERRED SLEEK TIMELINE PREDICTION RENDERER
# Renders identical sleek card and pill rows as requested by user
# =============================================================================
def get_weather_icon(condition: str) -> str:
    c = condition.lower() if condition else ""
    if any(w in c for w in ["thunder", "storm", "lightning", "વાવાઝોડું", "તોફાન", "વીજળી"]):
        return "⚡"
    if any(w in c for w in ["rain", "drizzle", "shower", "વરસાદ", "ઝાપટાં", "बारिश"]):
        return "🌧️"
    if any(w in c for w in ["snow", "sleet", "ice", "બરફ"]):
        return "❄️"
    if any(w in c for w in ["fog", "mist", "haze", "smoke", "ધુમ્મસ", "ધુમાડો"]):
        return "🌫️"
    if any(w in c for w in ["clear", "sunny", "સ્વચ્છ"]):
        return "☀️"
    return "☁️"

def extract_timeline_slots(engine: str, current_data: dict, forecast_data: dict, days: int = 1) -> list:
    slots = []
    days = max(1, min(days, 16))
    
    if engine == "owm" and forecast_data and "list" in forecast_data:
        max_slots = min(days * 8, len(forecast_data["list"]))
        for item in forecast_data["list"][:max_slots]:
            dt_txt = item.get("dt_txt", "")
            temp_val = round(item.get("main", {}).get("temp", 0.0), 1)
            cond_desc = item.get("weather", [{}])[0].get("description", "Clear").title()
            precip_mm = item.get("rain", {}).get("3h", 0.0)
            slots.append({
                "datetime": dt_txt,
                "temp": temp_val,
                "condition": cond_desc,
                "precip": precip_mm
            })
            
    elif engine == "open-meteo" and current_data:
        hourly = current_data.get("hourly", {})
        h_times = hourly.get("time", [])
        h_temps = hourly.get("temperature_2m", [])
        h_codes = hourly.get("weather_code", [])
        h_precip = hourly.get("precipitation", [])
        
        target_slots = days * 8
        count = 0
        
        for idx, t_str in enumerate(h_times):
            if count >= target_slots:
                break
            parts = t_str.split("T")
            d_str = parts[0]
            time_part = parts[1] if len(parts) > 1 else "00:00"
            try:
                hour = int(time_part.split(":")[0])
            except Exception:
                hour = 0
                
            # 3-hour intervals: 0, 3, 6, 9, 12, 15, 18, 21
            if hour % 3 == 0:
                formatted_dt = f"{d_str} {hour:02d}:00:00"
                c_temp = round(h_temps[idx], 1) if idx < len(h_temps) else 0.0
                c_code = h_codes[idx] if idx < len(h_codes) else 0
                c_cond = WMO_CODES.get(c_code, "Clear")
                c_precip = round(h_precip[idx], 1) if (idx < len(h_precip) and h_precip[idx] is not None) else 0.0
                
                slots.append({
                    "datetime": formatted_dt,
                    "temp": c_temp,
                    "condition": c_cond,
                    "precip": c_precip
                })
                count += 1
                
    return slots

def render_prediction_timeline(title: str, city_name: str, days: int, slot_items: list, lang_code: str, topic: str = "rain") -> str:
    loc_days = localize_digits(days, lang_code)
    localized_city = translate_to_language(city_name, lang_code)
    
    if topic == "rain":
        icon = "🌧️"
        if lang_code == "gu":
            header_text = f"વરસાદની આગાહી — આગામી {loc_days} દિવસ • {localized_city}"
        elif lang_code == "hi":
            header_text = f"वर्षा पूर्वानुमान — आगामी {loc_days} दिन • {localized_city}"
        else:
            header_text = f"Rain Prediction — Next {days} Day(s) • {city_name}"
    elif topic == "temp":
        icon = "🌡️"
        if lang_code == "gu":
            header_text = f"તાપમાન આગાહી — આગામી {loc_days} દિવસ • {localized_city}"
        elif lang_code == "hi":
            header_text = f"तापमान पूर्वानुमान — आगामी {loc_days} दिन • {localized_city}"
        else:
            header_text = f"Temperature Prediction — Next {days} Day(s) • {city_name}"
    else:
        icon = "🌦️"
        if lang_code == "gu":
            header_text = f"હવામાન આગાહી — આગામી {loc_days} દિવસ • {localized_city}"
        elif lang_code == "hi":
            header_text = f"मौसम पूर्वानुमान — आगामी {loc_days} दिन • {localized_city}"
        else:
            header_text = f"Weather Prediction — Next {days} Day(s) • {city_name}"

    html = '<div class="prediction-container">'
    html += f'<div class="prediction-header"><span style="font-size:1.35rem;">{icon}</span> <span>{header_text}</span></div>'
    html += '<div class="prediction-rows-list">'
    
    for item in slot_items:
        raw_dt = item.get("datetime", "")
        loc_dt = localize_digits(raw_dt, lang_code)
        
        raw_temp = f"{item.get('temp', 0.0)}°C"
        loc_temp = localize_digits(raw_temp, lang_code)
        
        raw_cond = item.get("condition", "Clear")
        cond_icon = get_weather_icon(raw_cond)
        loc_cond = localize_condition(raw_cond, lang_code)
        
        precip_val = item.get("precip", 0.0)
        if precip_val and precip_val > 0.05:
            loc_precip = localize_digits(f"{round(precip_val, 1)} mm", lang_code)
        else:
            loc_precip = "—"
            
        html += (
            '<div class="prediction-row">'
            f'<div class="pred-time-col"><span>⏱️</span> <span>{loc_dt}</span></div>'
            f'<div class="pred-temp-col">{loc_temp}</div>'
            f'<div class="pred-cond-col"><span>{cond_icon}</span> <span>{loc_cond}</span></div>'
            f'<div class="pred-precip-col">{loc_precip}</div>'
            '</div>'
        )
        
    html += '</div></div>'
    return html

# =============================================================================
# 10. QUESTION-SPECIFIC WEATHER INTELLIGENCE ANALYSIS & REASONING
# Accurately answers Date-Wise & Time-Wise Forecasts, Rain, Storms, Temperatures!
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

        daily = current_data.get("daily", {})
        daily_times = daily.get("time", [])
        daily_max = daily.get("temperature_2m_max", [])
        daily_min = daily.get("temperature_2m_min", [])
        daily_codes = daily.get("weather_code", [])
        daily_rain = daily.get("precipitation_sum", [])
        daily_prob = daily.get("precipitation_probability_max", [])

    else:
        city_name = current_data.get("name", "")
        country_code = current_data.get("sys", {}).get("country", "")
        temp = round(current_data.get("main", {}).get("temp", 0), 1)
        feels_like = round(current_data.get("main", {}).get("feels_like", 0), 1)
        humidity = current_data.get("main", {}).get("humidity", 0)
        wind_speed = current_data.get("wind", {}).get("speed", 0)
        condition = current_data.get("weather", [{}])[0].get("description", "Clear").title()

        daily_times, daily_max, daily_min, daily_codes, daily_rain, daily_prob = [], [], [], [], [], []
        if forecast_data and "list" in forecast_data:
            day_map = {}
            for item in forecast_data["list"]:
                date_str = item.get("dt_txt", "").split(" ")[0]
                if date_str not in day_map:
                    day_map[date_str] = []
                day_map[date_str].append(item)
            for d_str, items in list(day_map.items()):
                daily_times.append(d_str)
                daily_max.append(max(it["main"]["temp_max"] for it in items))
                daily_min.append(min(it["main"]["temp_min"] for it in items))
                daily_codes.append(0 if "clear" in items[0]["weather"][0]["main"].lower() else 3)
                daily_rain.append(sum(it.get("rain", {}).get("3h", 0) for it in items))
                daily_prob.append(int(items[0].get("pop", 0) * 100))

    full_country_name = get_country_name(country_code, lang_code)
    location_label = f"{city_name} ({full_country_name})" if full_country_name else city_name

    req_days, is_timewise = extract_requested_days(query)
    cards_html = None

    # Check Intents
    is_rain_query = any(k in q_lower for k in [
        "rain", "rainfall", "precipitation", "વરસાદ", "વારસાદ", "છાટા", "बारिश", "बरसात"
    ]) or "will it rain" in q_lower

    is_forecast_query = any(k in q_lower for k in [
        "day", "days", "divas", "divaso", "din", "dino", "દિવસે", "દિવસ", "દિવસો", "दिन", "दिनों",
        "forecast", "forecasting", "આગાહી", "aagahi", "agahi", "पूर्वानुमान", "मौसम पूर्वानुमान",
        "prediction", "predict", "overview", "week", "weekly", "outlook", "upcoming",
        "date", "date-wise", "datewise", "તારીખ", "તારીખવાર", "time", "time-wise", "timewise", "hourly",
        "સમય", "સમયવાર", "કલાકવાર", "समय", "समयवार", "कल", "kale", "tomorrow"
    ])

    is_temp_query = any(k in q_lower for k in [
        "temperature prediction", "તાપમાન આગાહી", "तापमान पूर्वानुमान"
    ])

    # -------------------------------------------------------------------------
    # INTENT 1: RAIN PREDICTION (TIMELINE LIST CARD)
    # -------------------------------------------------------------------------
    if is_rain_query:
        slots = extract_timeline_slots(engine, current_data, forecast_data, req_days)
        cards_html = render_prediction_timeline("Rain Prediction", city_name, req_days, slots, lang_code, topic="rain")
        
        loc_d_cond = localize_condition(condition, lang_code)
        loc_d_days = localize_digits(req_days, lang_code)
        loc_temp = localize_digits(f"{temp}°C", lang_code)
        
        if lang_code == "gu":
            narrative = f"{city_name} માટે આગામી {loc_d_days} દિવસની વરસાદની આગાહી. હાલનું તાપમાન {loc_temp} છે અને વાતાવરણ {loc_d_cond} છે."
        elif lang_code == "hi":
            narrative = f"{city_name} के लिए आगामी {loc_d_days} दिनों का वर्षा पूर्वानुमान। वर्तमान तापमान {loc_temp} है और मौसम {loc_d_cond} है।"
        else:
            narrative = f"Rain prediction for {city_name} over the next {req_days} day(s). Current temperature is {temp}°C with {condition} conditions."

    # -------------------------------------------------------------------------
    # INTENT 2: WEATHER & DATE-WISE / TIME-WISE FORECAST PREDICTION
    # -------------------------------------------------------------------------
    elif is_forecast_query or is_temp_query:
        topic_type = "temp" if is_temp_query else "weather"
        slots = extract_timeline_slots(engine, current_data, forecast_data, req_days)
        cards_html = render_prediction_timeline("Weather Prediction", city_name, req_days, slots, lang_code, topic=topic_type)
        
        loc_d_cond = localize_condition(condition, lang_code)
        loc_d_days = localize_digits(req_days, lang_code)
        loc_temp = localize_digits(f"{temp}°C", lang_code)
        
        if lang_code == "gu":
            narrative = f"{city_name} માટે આગામી {loc_d_days} દિવસનું હવામાન પૂર્વાનુમાન. હાલનું તાપમાન {loc_temp} છે અને વાતાવરણ {loc_d_cond} છે."
        elif lang_code == "hi":
            narrative = f"{city_name} के लिए आगामी {loc_d_days} दिनों का मौसम पूर्वानुमान। वर्तमान तापमान {loc_temp} है और मौसम {loc_d_cond} है।"
        else:
            narrative = f"Weather prediction for {city_name} over the next {req_days} day(s). Current temperature is {temp}°C with {condition} conditions."

    # -------------------------------------------------------------------------
    # INTENT 3: THUNDERSTORM & SEVERE ALERTS
    # -------------------------------------------------------------------------
    elif any(k in q_lower for k in ["thunderstorm", "storm", "lightning", "risk", "વાવાઝોડું", "તોફાન", "વીજળી", "तूफान", "आंधी", "बिजली"]):
        storm_days = []
        for i in range(min(6, len(daily_codes))):
            if daily_codes[i] in [95, 96, 99]:
                storm_days.append(daily_times[i])

        loc_temp = localize_digits(f"{temp}°C", lang_code)
        loc_wind = localize_digits(f"{wind_speed} m/s", lang_code)
        loc_cond = localize_condition(condition, lang_code)

        if storm_days:
            loc_storm_days = [localize_digits(s, lang_code) for s in storm_days]
            if lang_code == "gu":
                narrative = f"⚠️ {location_label} માટે વાવાઝોડાની ચેતવણી!\n\nઆગામી તારીખો પર વાવાઝોડાનું જોખમ છે: {', '.join(loc_storm_days)}. પવનની ગતિ {loc_wind} અને તાપમાન {loc_temp} રહેશે. કૃપા કરીને સાવચેત રહો!"
            elif lang_code == "hi":
                narrative = f"⚠️ {location_label} के लिए आंधी-तूफान की चेतावनी!\n\nइन तिथियों पर तूफान का खतरा है: {', '.join(loc_storm_days)}। तापमान {loc_temp} और हवा की गति {loc_wind} रहेगी।"
            else:
                narrative = f"⚠️ Thunderstorm Alert for {location_label}!\n\nRisk detected on: {', '.join(storm_days)}. Expect gusty winds ({wind_speed} m/s) and current temp of {temp}°C."
        else:
            if lang_code == "gu":
                narrative = f"☀️ {location_label} માટે વાવાઝોડાનો કોઈ ખતરો નથી:\n\nસારા સમાચાર! હવામાન ડેટા દર્શાવે છે કે આગામી દિવસોમાં {city_name} માં કોઈ વાવાઝોડું કે વીજળી પડવાની શક્યતા નથી. આકાશ {loc_cond} રહેશે, તાપમાન {loc_temp} અને પવનની ગતિ {loc_wind} રહેશે."
            elif lang_code == "hi":
                narrative = f"☀️ {location_label} के लिए आंधी-तूफान का कोई खतरा नहीं:\n\nअच्छी खबर! {city_name} में आने वाले दिनों में किसी तूफान का खतरा नहीं है। आसमान {loc_cond} रहेगा, तापमान {loc_temp} रहेगा।"
            else:
                narrative = f"☀️ No Thunderstorm Threat for {location_label}:\n\nGood news! Data indicates no storm threat for {city_name}. Skies will remain {condition} with temperature at {temp}°C."

    # -------------------------------------------------------------------------
    # INTENT 4: TEMPERATURE & THERMAL REPORT
    # -------------------------------------------------------------------------
    elif any(k in q_lower for k in ["temperature", "hot", "cold", "heat", "heatwave", "તાપમાન", "ગરમી", "ઠંડી", "तापमान", "गर्मी", "ठंड"]):
        today_max = round(daily_max[0], 1) if len(daily_max) > 0 else temp
        today_min = round(daily_min[0], 1) if len(daily_min) > 0 else temp
        tmrw_max = round(daily_max[1], 1) if len(daily_max) > 1 else temp
        tmrw_min = round(daily_min[1], 1) if len(daily_min) > 1 else temp

        loc_temp = localize_digits(f"{temp}°C", lang_code)
        loc_feels = localize_digits(f"{feels_like}°C", lang_code)
        loc_today_max = localize_digits(f"{today_max}°C", lang_code)
        loc_today_min = localize_digits(f"{today_min}°C", lang_code)
        loc_tmrw_max = localize_digits(f"{tmrw_max}°C", lang_code)
        loc_tmrw_min = localize_digits(f"{tmrw_min}°C", lang_code)
        loc_hum = localize_digits(f"{humidity}%", lang_code)
        loc_cond = localize_condition(condition, lang_code)

        if lang_code == "gu":
            narrative = (
                f"🌡️ {location_label} માટે તાપમાન રિપોર્ટ:\n\n"
                f"• વર્તમાન તાપમાન: {loc_temp} (અનુભવાય છે: {loc_feels})\n"
                f"• આજનું તાપમાન: મહત્તમ {loc_today_max} / લઘુત્તમ {loc_today_min}\n"
                f"• આવતીકાલનું અનુમાન: મહત્તમ {loc_tmrw_max} / લઘુત્તમ {loc_tmrw_min}\n\n"
                f"હાલમાં સાપેક્ષ ભેજ {loc_hum} છે અને આકાશ {loc_cond} છે."
            )
        elif lang_code == "hi":
            narrative = (
                f"🌡️ {location_label} के लिए तापमान रिपोर्ट:\n\n"
                f"• वर्तमान तापमान: {loc_temp} (अनुभूत: {loc_feels})\n"
                f"• आज का तापमान: अधिकतम {loc_today_max} / न्यूनतम {loc_today_min}\n"
                f"• कल का पूर्वानुमान: अधिकतम {loc_tmrw_max} / न्यूनतम {loc_tmrw_min}\n\n"
                f"वर्तमान सापेक्ष आर्द्रता {loc_hum} और आसमान {loc_cond} है।"
            )
        else:
            narrative = (
                f"🌡️ Temperature Report for {location_label}:\n\n"
                f"• Current Temperature: {temp}°C (Feels like: {feels_like}°C)\n"
                f"• Today's Range: High {today_max}°C / Low {today_min}°C\n"
                f"• Tomorrow's Forecast: High {tmrw_max}°C / Low {tmrw_min}°C\n\n"
                f"Current humidity is {humidity}% with {condition} conditions."
            )

    # -------------------------------------------------------------------------
    # DEFAULT: COMPREHENSIVE WEATHER OVERVIEW
    # -------------------------------------------------------------------------
    else:
        loc_temp = localize_digits(f"{temp}°C", lang_code)
        loc_feels = localize_digits(f"{feels_like}°C", lang_code)
        loc_hum = localize_digits(f"{humidity}%", lang_code)
        loc_wind = localize_digits(f"{wind_speed} m/s", lang_code)
        loc_cond = localize_condition(condition, lang_code)

        if lang_code == "gu":
            narrative = (
                f"🌤️ {location_label} માં વર્તમાન હવામાન:\n\n"
                f"હાલમાં {loc_cond} અનુભવાઈ રહ્યું છે. તાપમાન {loc_temp} છે (અનુભવાય છે {loc_feels}), "
                f"સાપેક્ષ ભેજ {loc_hum} છે અને પવનની ગતિ {loc_wind} છે."
            )
        elif lang_code == "hi":
            narrative = (
                f"🌤️ {location_label} में वर्तमान मौसम:\n\n"
                f"वर्तमान में {loc_cond} स्थिति है। तापमान {loc_temp} है (अनुभूत {loc_feels}), "
                f"नमी {loc_hum} और हवा की गति {loc_wind} है।"
            )
        else:
            narrative = (
                f"🌤️ Current Weather in {location_label}:\n\n"
                f"Currently experiencing {condition}. The temperature is {temp}°C (feels like {feels_like}°C), "
                f"with relative humidity at {humidity}% and wind blowing at {wind_speed} m/s."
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
        "cards_html": cards_html,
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

    st.markdown("#### 📅 Date-Wise & Time-Wise Predictions")
    btn_overview = st.button(f"5-Day Complete Weather Overview for {selected_target_city}")
    btn_3day = st.button(f"3-Day Date & Time-Wise Prediction for {selected_target_city}")
    btn_7day = st.button(f"7-Day (1 Week) Complete Forecast for {selected_target_city}")
    btn_14day = st.button(f"14-Day (2 Weeks) Outlook for {selected_target_city}")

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
elif btn_3day:
    prompt_query = f"3 days date and time wise forecast for {selected_target_city}"
elif btn_7day:
    prompt_query = f"7 days date wise weather forecast for {selected_target_city}"
elif btn_14day:
    prompt_query = f"14 days date wise weather forecast for {selected_target_city}"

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
                msg_lang = msg.get("lang_code", current_lang)
                msg_labels = UI_LABELS.get(msg_lang, UI_LABELS["en"])
                if "data" in msg and msg["data"]:
                    d = msg["data"]
                    if not d.get("cards_html"):
                        loc_display = d.get("localized_loc", f"{d['city']}, {d['country']}")
                        cond_display = localize_condition(d.get('condition', ''), msg_lang)
                        temp_disp = localize_digits(f"{d['temp']}°C", msg_lang)
                        hum_disp = localize_digits(f"{d['humidity']}%", msg_lang)
                        wind_disp = localize_digits(f"{d['wind_speed']} m/s", msg_lang)

                        metrics_html = (
                            '<div class="metrics-dashboard">'
                            f'<div class="metric-pill"><div class="metric-label">{msg_labels["location"]}</div><div class="metric-value" style="font-size:0.98rem;">{loc_display}</div></div>'
                            f'<div class="metric-pill"><div class="metric-label">{msg_labels["temperature"]}</div><div class="metric-value">{temp_disp}</div></div>'
                            f'<div class="metric-pill"><div class="metric-label">{msg_labels["sky_condition"]}</div><div class="metric-value" style="font-size:0.95rem;">{cond_display}</div></div>'
                            f'<div class="metric-pill"><div class="metric-label">{msg_labels["humidity"]}</div><div class="metric-value">{hum_disp}</div></div>'
                            f'<div class="metric-pill"><div class="metric-label">{msg_labels["wind_speed"]}</div><div class="metric-value">{wind_disp}</div></div>'
                            '</div>'
                        )
                        st.markdown(metrics_html, unsafe_allow_html=True)

                st.markdown(msg["content"], unsafe_allow_html=True)

                if msg.get("audio"):
                    audio_html = (
                        '<div class="audio-player-card" style="margin-bottom: 14px;">'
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

    # Build question-specific weather analysis with full localized country name
    analysis = build_weather_analysis(active_input, engine, current_data, forecast_data, current_lang)

    # Narrative text processing
    narrative_text = analysis["narrative"]
    if current_lang in ["fr", "es"]:
        with st.spinner(f"Translating response into {selected_lang_name}..."):
            narrative_text = translate_to_language(narrative_text, current_lang)
    translated_text = localize_digits(narrative_text, current_lang)

    # Localize Card Values to the selected language
    localized_city = translate_to_language(analysis["city"], current_lang)
    country_full = analysis["country"]
    if country_full:
        localized_loc = f"{localized_city} ({country_full})"
    else:
        localized_loc = localized_city
    localized_cond = localize_condition(analysis["condition"], current_lang)

    analysis["localized_loc"] = localized_loc
    analysis["localized_cond"] = localized_cond

    live_temp = localize_digits(f"{analysis['temp']}°C", current_lang)
    live_hum = localize_digits(f"{analysis['humidity']}%", current_lang)
    live_wind = localize_digits(f"{analysis['wind_speed']} m/s", current_lang)

    # Generate Voice Speech
    audio_data = None
    if enable_voice:
        with st.spinner(f"Synthesizing voice audio in {selected_lang_name}..."):
            audio_data = generate_voice_audio(translated_text, current_lang)

    # Determine display content: Separate cards HTML if available, or pre-wrapped narrative
    if analysis.get("cards_html"):
        display_content = analysis["cards_html"]
    else:
        display_content = f'<div style="font-size: 1.02rem; line-height: 1.6; color: #f1f5f9; margin-bottom: 8px; white-space: pre-wrap;">{translated_text}</div>'

    # Display Assistant Response
    with st.chat_message("assistant", avatar="🤖"):
        if not analysis.get("cards_html"):
            live_metrics_html = (
                '<div class="metrics-dashboard">'
                f'<div class="metric-pill"><div class="metric-label">{labels["location"]}</div><div class="metric-value" style="font-size:0.98rem;">{localized_loc}</div></div>'
                f'<div class="metric-pill"><div class="metric-label">{labels["temperature"]}</div><div class="metric-value">{live_temp}</div></div>'
                f'<div class="metric-pill"><div class="metric-label">{labels["sky_condition"]}</div><div class="metric-value" style="font-size:0.95rem;">{localized_cond}</div></div>'
                f'<div class="metric-pill"><div class="metric-label">{labels["humidity"]}</div><div class="metric-value">{live_hum}</div></div>'
                f'<div class="metric-pill"><div class="metric-label">{labels["wind_speed"]}</div><div class="metric-value">{live_wind}</div></div>'
                '</div>'
            )
            st.markdown(live_metrics_html, unsafe_allow_html=True)

        st.markdown(display_content, unsafe_allow_html=True)

        if audio_data:
            live_audio_html = (
                '<div class="audio-player-card" style="margin-bottom: 14px;">'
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
        "content": display_content,
        "data": analysis,
        "audio": audio_data,
        "lang_label": selected_lang_name,
        "lang_code": current_lang,
        "is_error": False
    })
