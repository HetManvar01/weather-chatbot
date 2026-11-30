import re
import tempfile
import time
import streamlit as st
import requests
from gtts import gTTS
from deep_translator import GoogleTranslator, MyMemoryTranslator

st.set_page_config(page_title="Weather Chatbot", page_icon="ЁЯМдя╕П", layout="wide")

st.markdown(""" <style> .stApp { background: linear-gradient(135deg, #0a1628 0%, #0d2137 50%, #0a2744 100%); color: #e0f4f8; } .main .block-container { background: transparent; padding-top: 2rem; } [data-testid="stSidebar"] { background: linear-gradient(180deg, #0d2137 0%, #0a1e30 100%); border-right: 1px solid #1a4a6e; } [data-testid="stSidebar"] * { color: #b0dce8 !important; } [data-testid="stSidebar"] input { background: #0d2f47 !important; border: 1px solid #1e6091 !important; color: #e0f4f8 !important; border-radius: 8px; } [data-testid="stSidebar"] .stSelectbox > div > div { background: #0d2f47 !important; border: 1px solid #1e6091 !important; color: #e0f4f8 !important; border-radius: 8px; } h1 { background: linear-gradient(90deg, #00c9d4, #0ea5e9, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; font-size: 2.4rem !important; font-weight: 800 !important; letter-spacing: -0.5px; } h3 { color: #38bdf8 !important; font-weight: 700 !important; } [data-testid="metric-container"] { background: linear-gradient(135deg, #0d2f47 0%, #0a3a57 100%); border: 1px solid #1e6091; border-radius: 14px; padding: 1.2rem 1.4rem !important; box-shadow: 0 4px 20px rgba(0, 180, 220, 0.15); } [data-testid="metric-container"] label, [data-testid="metric-container"] [data-testid="stMetricLabel"] p { color: #7dd3fc !important; font-size: 0.85rem !important; font-weight: 600 !important; letter-spacing: 0.5px; } [data-testid="stMetricValue"], [data-testid="stMetricValue"] > div { color: #ffffff !important; font-size: 1.8rem !important; font-weight: 800 !important; -webkit-text-fill-color: #ffffff !important; } [data-testid="stMetricDelta"] { color: #00c9d4 !important; font-size: 0.82rem !important; -webkit-text-fill-color: #00c9d4 !important; } [data-testid="stChatMessage"] { background: linear-gradient(135deg, #0d2f47 0%, #0a3a57 100%) !important; border: 1px solid #1e6091; border-radius: 14px !important; margin-bottom: 0.8rem; } [data-testid="stChatMessage"] p { color: #e0f4f8 !important; } [data-testid="stChatInputTextArea"] { background: #0d2f47 !important; border: 1px solid #1e6091 !important; color: #e0f4f8 !important; border-radius: 12px !important; } [data-testid="stChatInputTextArea"]:focus { border-color: #00c9d4 !important; box-shadow: 0 0 0 3px rgba(0, 201, 212, 0.2) !important; } hr { border-color: #1e6091 !important; opacity: 0.6; } .stSpinner > div { border-top-color: #00c9d4 !important; } audio { filter: invert(1) hue-rotate(180deg); border-radius: 8px; width: 100%; } [data-testid="stAlert"] { background: rgba(220, 38, 38, 0.15) !important; border: 1px solid rgba(220, 38, 38, 0.4) !important; border-radius: 10px !important; color: #fca5a5 !important; } strong { color: #38bdf8 !important; } ::-webkit-scrollbar { width: 6px; } ::-webkit-scrollbar-track { background: #0a1628; } ::-webkit-scrollbar-thumb { background: #1e6091; border-radius: 4px; } ::-webkit-scrollbar-thumb:hover { background: #00c9d4; } div[data-testid="stButton"] > button { background: rgba(14, 165, 233, 0.07) !important; border: 1px solid #1e6091 !important; border-radius: 20px !important; color: #7dd3fc !important; font-size: 0.76rem !important; padding: 0.32rem 0.7rem !important; width: 100% !important; text-align: left !important; margin-bottom: 4px !important; transition: all 0.2s ease !important; white-space: normal !important; height: auto !important; line-height: 1.4 !important; } div[data-testid="stButton"] > button:hover { background: rgba(0, 201, 212, 0.15) !important; border-color: #00c9d4 !important; color: #00c9d4 !important; transform: translateX(4px) !important; } .forecast-row { display: flex; align-items: center; gap: 12px; background: rgba(13,47,71,0.6); border: 1px solid #1e6091; border-radius: 10px; padding: 10px 14px; margin-bottom: 6px; } .forecast-time { color: #7dd3fc; font-size: 0.8rem; min-width: 130px; } .forecast-temp { color: #fff; font-weight: 700; min-width: 70px; } .forecast-desc { color: #b0dce8; font-size: 0.85rem; flex: 1; } .forecast-rain { color: #38bdf8; font-size: 0.82rem; min-width: 80px; } .forecast-humidity { color: #a78bfa; font-size: 0.82rem; min-width: 60px; } .forecast-wind { color: #6ee7b7; font-size: 0.82rem; } </style> """, unsafe_allow_html=True)


SPEECH = {
    "en": {
        "rain": "Rain is expected in {city} over the next {days} days, totalling {mm} millimetres. Carry an umbrella.",
        "norain": "No significant rain is expected in {city} over the next {days} days.",
        "temp": "In {city}, temperatures will range from {tmin} to {tmax} degrees over the next {days} days.",
        "humidity": "The average humidity in {city} over the next {days} days is {avg} percent, which is {level}.",
        "wind": "Wind speeds in {city} will average {avg} metres per second over the next {days} days, which is {level}.",
        "storm": "Warning: Thunderstorm conditions are expected in {city} over the next {days} days. Please stay safe.",
        "nostorm": "No storm or thunderstorm is expected in {city} over the next {days} days.",
        "current": "City: {city}. Temperature: {temp} degrees Celsius. Weather: {desc}. Humidity: {humidity} percent.",
    },
    "hi": {
        "rain": "{city} рдореЗрдВ рдЕрдЧрд▓реЗ {days} рджрд┐рдиреЛрдВ рдореЗрдВ рдмрд╛рд░рд┐рд╢ рдХреА рд╕рдВрднрд╛рд╡рдирд╛ рд╣реИ, рдХреБрд▓ {mm} рдорд┐рд▓реАрдореАрдЯрд░ред рдЫрд╛рддрд╛ рд╕рд╛рде рд░рдЦреЗрдВред",
        "norain": "{city} рдореЗрдВ рдЕрдЧрд▓реЗ {days} рджрд┐рдиреЛрдВ рдореЗрдВ рдХреЛрдИ рдЦрд╛рд╕ рдмрд╛рд░рд┐рд╢ рдХреА рд╕рдВрднрд╛рд╡рдирд╛ рдирд╣реАрдВ рд╣реИред",
        "temp": "{city} рдореЗрдВ рдЕрдЧрд▓реЗ {days} рджрд┐рдиреЛрдВ рдореЗрдВ рддрд╛рдкрдорд╛рди {tmin} рд╕реЗ {tmax} рдбрд┐рдЧреНрд░реА рдХреЗ рдмреАрдЪ рд░рд╣реЗрдЧрд╛ред",
        "humidity": "{city} рдореЗрдВ рдЕрдЧрд▓реЗ {days} рджрд┐рдиреЛрдВ рдореЗрдВ рдФрд╕рдд рдирдореА {avg} рдкреНрд░рддрд┐рд╢рдд рд╣реИ, рдЬреЛ {level} рд╣реИред",
        "wind": "{city} рдореЗрдВ рдЕрдЧрд▓реЗ {days} рджрд┐рдиреЛрдВ рдореЗрдВ рд╣рд╡рд╛ рдХреА рдФрд╕рдд рдЧрддрд┐ {avg} рдореАрдЯрд░ рдкреНрд░рддрд┐ рд╕реЗрдХрдВрдб рд░рд╣реЗрдЧреА, рдЬреЛ {level} рд╣реИред",
        "storm": "рдЪреЗрддрд╛рд╡рдиреА: {city} рдореЗрдВ рдЕрдЧрд▓реЗ {days} рджрд┐рдиреЛрдВ рдореЗрдВ рдЖрдВрдзреА рддреВрдлрд╝рд╛рди рдХреА рд╕рдВрднрд╛рд╡рдирд╛ рд╣реИред рдХреГрдкрдпрд╛ рд╕реБрд░рдХреНрд╖рд┐рдд рд░рд╣реЗрдВред",
        "nostorm": "{city} рдореЗрдВ рдЕрдЧрд▓реЗ {days} рджрд┐рдиреЛрдВ рдореЗрдВ рдХрд┐рд╕реА рддреВрдлрд╝рд╛рди рдХреА рд╕рдВрднрд╛рд╡рдирд╛ рдирд╣реАрдВ рд╣реИред",
        "current": "рд╢рд╣рд░ {city}ред рддрд╛рдкрдорд╛рди {temp} рдбрд┐рдЧреНрд░реА рд╕реЗрд▓реНрд╕рд┐рдпрд╕ред рдореМрд╕рдо {desc}ред рдирдореА {humidity} рдкреНрд░рддрд┐рд╢рддред",
    },
    "gu": {
        "rain": "{city} ркорк╛ркВ ркЖркЧрк╛ркорлА {days} ркжрк┐рк╡рк╕ркорк╛ркВ рк╡рк░рк╕рк╛ркжркирлА рк╢ркХрлНркпркдрк╛ ркЫрлЗ, ркХрлБрк▓ {mm} ркорк┐рк▓рлАркорлАркЯрк░. ркЫркдрлНрк░рлА рк╕рк╛ркерлЗ рк░рк╛ркЦрлЛ.",
        "norain": "{city} ркорк╛ркВ ркЖркЧрк╛ркорлА {days} ркжрк┐рк╡рк╕ркорк╛ркВ ркХрлЛркИ ркЦрк╛рк╕ рк╡рк░рк╕рк╛ркжркирлА рк╢ркХрлНркпркдрк╛ ркиркерлА.",
        "temp": "{city} ркорк╛ркВ ркЖркЧрк╛ркорлА {days} ркжрк┐рк╡рк╕ркорк╛ркВ ркдрк╛рккркорк╛рки {tmin} ркерлА {tmax} ркбрк┐ркЧрлНрк░рлА рк╡ркЪрлНркЪрлЗ рк░рк╣рлЗрк╢рлЗ.",
        "humidity": "{city} ркорк╛ркВ ркЖркЧрк╛ркорлА {days} ркжрк┐рк╡рк╕ркорк╛ркВ рк╕рк░рлЗрк░рк╛рк╢ ркнрлЗркЬ {avg} ркЯркХрк╛ ркЫрлЗ, ркЬрлЗ {level} ркЫрлЗ.",
        "wind": "{city} ркорк╛ркВ ркЖркЧрк╛ркорлА {days} ркжрк┐рк╡рк╕ркорк╛ркВ рккрк╡ркиркирлА рк╕рк░рлЗрк░рк╛рк╢ ркЭркбркк {avg} ркорлАркЯрк░ рккрлНрк░ркдрк┐ рк╕рлЗркХркирлНркб рк░рк╣рлЗрк╢рлЗ, ркЬрлЗ {level} ркЫрлЗ.",
        "storm": "ркЪрлЗркдрк╡ркгрлА: {city} ркорк╛ркВ ркЖркЧрк╛ркорлА {days} ркжрк┐рк╡рк╕ркорк╛ркВ рк╡рк╛рк╡рк╛ркЭрлЛркбрк╛ркирлА рк╢ркХрлНркпркдрк╛ ркЫрлЗ. ркХрлГрккрк╛ ркХрк░рлАркирлЗ рк╕рлБрк░ркХрлНрк╖рк┐ркд рк░рк╣рлЛ.",
        "nostorm": "{city} ркорк╛ркВ ркЖркЧрк╛ркорлА {days} ркжрк┐рк╡рк╕ркорк╛ркВ ркХрлЛркИ рк╡рк╛рк╡рк╛ркЭрлЛркбрк╛ркирлА рк╢ркХрлНркпркдрк╛ ркиркерлА.",
        "current": "рк╢рк╣рлЗрк░ {city}. ркдрк╛рккркорк╛рки {temp} ркбрк┐ркЧрлНрк░рлА рк╕рлЗрк▓рлНрк╕рк┐ркпрк╕. рк╣рк╡рк╛ркорк╛рки {desc}. ркнрлЗркЬ {humidity} ркЯркХрк╛.",
    },
    "fr": {
        "rain": "De la pluie est pr├йvue ├а {city} pour les {days} prochains jours, soit {mm} millim├иtres au total. Prenez un parapluie.",
        "norain": "Aucune pluie significative n'est pr├йvue ├а {city} pour les {days} prochains jours.",
        "temp": "├А {city}, les temp├йratures varieront de {tmin} ├а {tmax} degr├йs au cours des {days} prochains jours.",
        "humidity": "L'humidit├й moyenne ├а {city} sur les {days} prochains jours est de {avg} pour cent, ce qui est {level}.",
        "wind": "├А {city}, la vitesse moyenne du vent sera de {avg} m├иtres par seconde sur les {days} prochains jours, ce qui est {level}.",
        "storm": "Attention : des orages sont pr├йvus ├а {city} pour les {days} prochains jours. Soyez prudent.",
        "nostorm": "Aucun orage n'est pr├йvu ├а {city} pour les {days} prochains jours.",
        "current": "Ville : {city}. Temp├йrature : {temp} degr├йs Celsius. M├йt├йo : {desc}. Humidit├й : {humidity} pour cent.",
    },
    "es": {
        "rain": "Se espera lluvia en {city} durante los pr├│ximos {days} d├нas, con un total de {mm} mil├нmetros. Lleve un paraguas.",
        "norain": "No se espera lluvia significativa en {city} durante los pr├│ximos {days} d├нas.",
        "temp": "En {city}, las temperaturas variar├бn de {tmin} a {tmax} grados durante los pr├│ximos {days} d├нas.",
        "humidity": "La humedad promedio en {city} durante los pr├│ximos {days} d├нas es del {avg} por ciento, lo cual es {level}.",
        "wind": "En {city}, la velocidad media del viento ser├б de {avg} metros por segundo durante los pr├│ximos {days} d├нas, lo cual es {level}.",
        "storm": "Advertencia: se esperan tormentas en {city} durante los pr├│ximos {days} d├нas. Por favor, tenga cuidado.",
        "nostorm": "No se esperan tormentas en {city} durante los pr├│ximos {days} d├нas.",
        "current": "Ciudad: {city}. Temperatura: {temp} grados Celsius. Clima: {desc}. Humedad: {humidity} por ciento.",
    },
}

LEVELS = {
    "en": {"high": "high", "moderate": "moderate", "low": "low", "strong": "strong", "light": "light"},
    "hi": {"high": "рдЬрд╝реНрдпрд╛рджрд╛", "moderate": "рдордзреНрдпрдо", "low": "рдХрдо", "strong": "рддреЗрдЬрд╝", "light": "рд╣рд▓реНрдХреА"},
    "gu": {"high": "рк╡ркзрк╛рк░рлЗ", "moderate": "ркоркзрлНркпрко", "low": "ркУркЫрлЛ", "strong": "ркдрлЗркЬ", "light": "рк╣рк│рк╡рлА"},
    "fr": {"high": "├йlev├йe", "moderate": "mod├йr├йe", "low": "faible", "strong": "forte", "light": "faible"},
    "es": {"high": "alta", "moderate": "moderada", "low": "baja", "strong": "fuerte", "light": "ligera"},
}

CONDITIONS = {
    "clear sky":            {"hi": "рд╕рд╛рдлрд╝ рдЖрд╕рдорд╛рди", "gu": "рк╕рлНрк╡ркЪрлНркЫ ркЖркХрк╛рк╢", "fr": "ciel d├йgag├й", "es": "cielo despejado"},
    "few clouds":           {"hi": "рд╣рд▓реНрдХреЗ рдмрд╛рджрд▓", "gu": "ркерлЛркбрк╛ рк╡рк╛ркжрк│рлЛ", "fr": "quelques nuages", "es": "pocas nubes"},
    "scattered clouds":     {"hi": "рдмрд┐рдЦрд░реЗ рд╣реБрдП рдмрд╛рджрд▓", "gu": "рк╡рк┐ркЦрк░рк╛ркпрлЗрк▓рк╛ рк╡рк╛ркжрк│рлЛ", "fr": "nuages ├йpars", "es": "nubes dispersas"},
    "broken clouds":        {"hi": "рдЖрдВрд╢рд┐рдХ рдмрд╛рджрд▓", "gu": "ркЖркВрк╢рк┐ркХ рк╡рк╛ркжрк│ркЫрк╛ркпрлБркВ", "fr": "nuageux", "es": "nubosidad parcial"},
    "overcast clouds":      {"hi": "рдШрдиреЗ рдмрд╛рджрд▓", "gu": "ркЧрк╛ркв рк╡рк╛ркжрк│рлЛ", "fr": "ciel couvert", "es": "cielo cubierto"},
    "light rain":           {"hi": "рд╣рд▓реНрдХреА рдмрд╛рд░рд┐рд╢", "gu": "рк╣рк│рк╡рлЛ рк╡рк░рк╕рк╛ркж", "fr": "pluie l├йg├иre", "es": "lluvia ligera"},
    "moderate rain":        {"hi": "рдордзреНрдпрдо рдмрд╛рд░рд┐рд╢", "gu": "ркоркзрлНркпрко рк╡рк░рк╕рк╛ркж", "fr": "pluie mod├йr├йe", "es": "lluvia moderada"},
    "heavy intensity rain": {"hi": "рднрд╛рд░реА рдмрд╛рд░рд┐рд╢", "gu": "ркнрк╛рк░рлЗ рк╡рк░рк╕рк╛ркж", "fr": "forte pluie", "es": "lluvia intensa"},
    "shower rain":          {"hi": "рдмреМрдЫрд╛рд░реЗрдВ", "gu": "ркЭрк╛рккркЯрк╛ркВ", "fr": "averses", "es": "chubascos"},
    "thunderstorm":         {"hi": "рдЖрдВрдзреА рддреВрдлрд╝рд╛рди", "gu": "рк╡рк╛рк╡рк╛ркЭрлЛркбрлБркВ", "fr": "orage", "es": "tormenta"},
    "mist":                 {"hi": "рдзреБрдВрдз", "gu": "ркЭрк╛ркХрк│", "fr": "brume", "es": "neblina"},
    "haze":                 {"hi": "рдзреБрдВрдз рднрд░рд╛ рдореМрд╕рдо", "gu": "ркзрлБркорлНркорк╕", "fr": "brume s├иche", "es": "calima"},
    "fog":                  {"hi": "рдХреЛрд╣рд░рд╛", "gu": "ркзрлБркорлНркорк╕", "fr": "brouillard", "es": "niebla"},
    "smoke":                {"hi": "рдзреБрдЖрдВ", "gu": "ркзрлБркорк╛ркбрлЛ", "fr": "fum├йe", "es": "humo"},
}


MM_CODES = {"hi": "hi-IN", "gu": "gu-IN", "fr": "fr-FR", "es": "es-ES"}


@st.cache_data(show_spinner=False, ttl=3600)
def translate_text(text, lang):
    """Google Translate first, then MyMemory. Raises if both fail (so failures are never cached)."""
    for _ in range(2):
        try:
            out = GoogleTranslator(source="en", target=lang).translate(text)
            if out:
                return out
        except Exception:
            time.sleep(1)
    try:
        out = MyMemoryTranslator(source="en-US", target=MM_CODES.get(lang, lang)).translate(text)
        if out and "MYMEMORY WARNING" not in out.upper():
            return out
    except Exception:
        pass
    raise RuntimeError("translation unavailable")


def play_audio(kind, language, **p):
    """Translate the English answer into the chosen language with Google Translate and speak it. If translation services are blocked, fall back to built-in translations, then English."""
    lang = language if language in SPEECH else "en"
    en_text = SPEECH["en"][kind].format(**p)
    text = en_text
    if lang != "en":
        try:
            text = translate_text(en_text, lang)
        except Exception:
            q = dict(p)
            if "level" in q:
                q["level"] = LEVELS[lang].get(q["level"], q["level"])
            if "desc" in q:
                q["desc"] = CONDITIONS.get(str(q["desc"]).lower(), {}).get(lang, q["desc"])
            text = SPEECH[lang][kind].format(**q)
        st.markdown("ЁЯЧгя╕П " + text)
    for _ in range(3):
        try:
            tts = gTTS(text=text, lang=lang)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
                tts.save(tmp.name)
                st.audio(tmp.name, format="audio/mp3")
            return
        except Exception:
            time.sleep(1.5)
    st.caption("ЁЯФЗ Voice service is busy right now. Please ask again in a few seconds.")

st.title("ЁЯМжя╕П Weather Chatbot")

if "triggered_question" not in st.session_state:
    st.session_state.triggered_question = ""

# тФАтФА SIDEBAR тФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФА
with st.sidebar:
    st.header("тЪЩя╕П Settings")
    api_key = st.text_input("Enter OpenWeatherMap API Key", type="password")
    language = st.selectbox(
        "Reply Language",
        ["en", "hi", "gu", "fr", "es"],
        format_func=lambda x: {
            "en": "English", "hi": "Hindi", "gu": "Gujarati",
            "fr": "French", "es": "Spanish"
        }[x]
    )

    st.divider()
    st.markdown("### ЁЯТм Quick Questions")
    st.caption("Click a question, then type your city name in the chat!")

    # ЁЯМзя╕П Rain Prediction
    st.markdown("**ЁЯМзя╕П Rain Prediction**")
    for q in [
        "Will it rain tomorrow in [city]?",
        "Rain prediction for next 2 days in [city]?",
        "How much rainfall in [city] this week?",
        "Chance of rain in [city] next 3 days?",
        "Rain forecast for [city] next 5 days?",
    ]:
        if st.button(q, key=f"r_{q}"):
            st.session_state.triggered_question = q
            st.rerun()

    # ЁЯМбя╕П Temperature Forecast
    st.markdown("**ЁЯМбя╕П Temperature Forecast**")
    for q in [
        "Max and min temperature in [city] tomorrow?",
        "How hot will [city] be next 3 days?",
        "Temperature forecast for [city] this week?",
        "Temperature trend for [city] next 5 days?",
    ]:
        if st.button(q, key=f"t_{q}"):
            st.session_state.triggered_question = q
            st.rerun()

    # ЁЯТз Humidity & Wind
    st.markdown("**ЁЯТз Humidity & Wind**")
    for q in [
        "Humidity forecast for [city] tomorrow?",
        "Is it going to be humid in [city] next 3 days?",
        "Wind speed forecast for [city] this week?",
        "How windy will [city] be tomorrow?",
    ]:
        if st.button(q, key=f"h_{q}"):
            st.session_state.triggered_question = q
            st.rerun()

    # тЫИя╕П Storm & Thunderstorm
    st.markdown("**тЫИя╕П Storm & Thunderstorm**")
    for q in [
        "Is there a thunderstorm warning for [city] today?",
        "Will there be a storm in [city] next 2 days?",
        "Storm forecast for [city] tomorrow?",
        "Is [city] at risk of thunderstorm this week?",
    ]:
        if st.button(q, key=f"s_{q}"):
            st.session_state.triggered_question = q
            st.rerun()

# тФАтФА Helpers тФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФАтФА
KNOWN_CITIES = [
    "new york", "new delhi", "los angeles", "san francisco", "kuala lumpur",
    "hong kong", "saint petersburg", "rio de janeiro", "buenos aires",
    "mexico city", "cape town",
]
TIME_WORDS = r"\b(?:(?:for|in)\s+)?(?:this week|next week|this weekend|today|tonight|tomorrow|right now|now|(?:the\s+)?next\s+\d+\s+days?|\d+\s+days?)\b"

def extract_city(text):
    lower = text.lower()
    if "[city]" in lower:
        return None
    for city in KNOWN_CITIES:
        if city in lower:
            return city.title()
    text = re.sub(TIME_WORDS, "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip(" ?.!,")
    match = re.search(r"\b(?:in|for|at)\s+([A-Za-z]+(?: [A-Za-z]+){0,2}?)[\?\.\!,]?$", text, re.IGNORECASE)
    if match:
        return match.group(1).strip().title()
    last_word = re.sub(r"[^\w]", "", text.split()[-1]) if text.split() else ""
    return last_word.title()

def detect_intent(text):
    t = text.lower()
    if any(w in t for w in ["thunder", "storm", "lightning"]):       return "storm"
    if any(w in t for w in ["rain", "drizzle", "shower", "rainfall"]): return "rain"
    if any(w in t for w in ["humid", "humidity", "moisture"]):        return "humidity"
    if any(w in t for w in ["wind", "windy", "gust"]):                return "wind"
    if any(w in t for w in ["temp", "hot", "cold", "max", "min", "high", "low", "degree", "heat"]): return "temperature"
    if any(w in t for w in ["forecast", "next", "tomorrow", "days", "week", "prediction"]): return "forecast"
    return "current"

def extract_days(text):
    m = re.search(r"next\s+(\d+)\s+day", text, re.IGNORECASE)
    if m: return int(m.group(1))
    if "tomorrow" in text.lower(): return 1
    if "week"     in text.lower(): return 7
    return 2

def fetch_forecast(city, key, days):
    cnt = min(days * 8, 40)
    url = (f"http://api.openweathermap.org/data/2.5/forecast"
           f"?q={city}&appid={key}&units=metric&cnt={cnt}")
    return requests.get(url).json()

def emoji_for(desc):
    d = desc.lower()
    if "thunder" in d:
