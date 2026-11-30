import streamlit as st
import requests
import os
from io import BytesIO
from anthropic import Anthropic
from gtts import gTTS

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Multilingual AI Weather Chatbot",
    page_icon="🌦️",
    layout="centered"
)

st.title("🌦️ Multilingual AI Weather Chatbot")
st.caption("Chat in your language and listen to AI responses.")

# ==========================================
# LANGUAGE SETTINGS
# ==========================================

LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Gujarati": "gu",
    "French": "fr",
    "Spanish": "es"
}

TTS_CODES = {
    "en": "en",
    "hi": "hi",
    "gu": "gu",
    "fr": "fr",
    "es": "es"
}

# ==========================================
# API KEY SETTINGS
# ==========================================

def get_secret(key):
    try:
        return st.secrets.get(key, os.getenv(key, ""))
    except Exception:
        return os.getenv(key, "")


# ==========================================
# SESSION STATE
# ==========================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "api_history" not in st.session_state:
    st.session_state.api_history = []


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("⚙️ Settings")

    language_name = st.selectbox(
        "Select Your Language",
        list(LANGUAGES.keys())
    )

    selected_language = LANGUAGES[language_name]

    st.divider()

    st.subheader("🔑 API Keys")

    anthropic_key = st.text_input(
        "Claude API Key",
        value=get_secret("ANTHROPIC_API_KEY"),
        type="password"
    )

    weather_key = st.text_input(
        "OpenWeatherMap API Key",
        value=get_secret("OPENWEATHER_API_KEY"),
        type="password"
    )

    st.divider()

    st.subheader("🌍 Weather Location")

    city = st.text_input(
        "City Name",
        placeholder="Example: Ahmedabad"
    )

    country = st.text_input(
        "Country Code (Optional)",
        placeholder="Example: IN, US, GB"
    )

    st.caption(
        "Examples: IN = India, US = USA, GB = United Kingdom"
    )

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.api_history = []
        st.rerun()

    st.markdown("### Supported Languages")
    st.write("🇬🇧 English")
    st.write("🇮🇳 Hindi")
    st.write("🇮🇳 Gujarati")
    st.write("🇫🇷 French")
    st.write("🇪🇸 Spanish")


# ==========================================
# WEATHER QUESTION DETECTION
# ==========================================

WEATHER_KEYWORDS = [
    # English
    "weather", "temperature", "forecast",
    "rain", "humidity", "wind", "climate",

    # Hindi
    "मौसम", "तापमान", "बारिश",

    # Gujarati
    "હવામાન", "તાપમાન", "વરસાદ",

    # French
    "météo", "température", "pluie",

    # Spanish
    "clima", "temperatura", "lluvia"
]


def is_weather_question(message):

    message = message.lower()

    return any(
        keyword in message
        for keyword in WEATHER_KEYWORDS
    )


# ==========================================
# WEATHER FUNCTION
# ==========================================

def get_weather(city_name, country_code, api_key):

    if not api_key:
        return "Weather API key is missing."

    if not city_name.strip():
        return "Please enter a city name in the sidebar."

    location = city_name.strip()

    if country_code.strip():
        location += "," + country_code.strip()

    try:

        # Geocoding API
        geo_url = "https://api.openweathermap.org/geo/1.0/direct"

        geo_response = requests.get(
            geo_url,
            params={
                "q": location,
                "limit": 1,
                "appid": api_key
            },
            timeout=15
        )

        geo_response.raise_for_status()

        geo_data = geo_response.json()

        if not geo_data:
            return "City not found. Please check the city and country code."

        lat = geo_data[0]["lat"]
        lon = geo_data[0]["lon"]

        city_name = geo_data[0]["name"]
        country_name = geo_data[0].get("country", "")

        # Current Weather API
        weather_url = "https://api.openweathermap.org/data/2.5/weather"

        response = requests.get(
            weather_url,
            params={
                "lat": lat,
                "lon": lon,
                "appid": api_key,
                "units": "metric"
            },
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        temperature = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        description = data["weather"][0]["description"]
        wind_speed = data["wind"]["speed"]

        return f"""
LIVE WEATHER DATA:

City: {city_name}, {country_name}
Temperature: {temperature}°C
Feels Like: {feels_like}°C
Weather Condition: {description}
Humidity: {humidity}%
Wind Speed: {wind_speed} m/s
"""

    except requests.exceptions.HTTPError:
        return "Weather API error. Please check your API key and city."

    except requests.exceptions.RequestException:
        return "Unable to connect to the weather service."

    except Exception as e:
        return f"Weather error: {str(e)}"


# ==========================================
# CLAUDE MULTILINGUAL AI FUNCTION
# ==========================================

def get_ai_response(user_message):

    if not anthropic_key:
        raise ValueError("Please enter your Claude API key.")

    client = Anthropic(
        api_key=anthropic_key
    )

    # Get weather information when required
    weather_context = ""

    if is_weather_question(user_message):

        if city.strip():

            weather_context = get_weather(
                city,
                country,
                weather_key
            )

        else:

            weather_context = (
                "No city has been entered in the sidebar. "
                "Ask the user to provide a city and country."
            )

    # Create prompt in the user's selected language
    final_message = user_message

    if weather_context:
        final_message += (
            "\n\n"
            "SYSTEM WEATHER INFORMATION:\n"
            + weather_context
        )

    # Direct multilingual response from Claude
    system_prompt = f"""
You are a friendly multilingual AI assistant and weather chatbot.

The user's selected language is {language_name}.

IMPORTANT LANGUAGE RULES:

1. Always respond in {language_name}.
2. If Gujarati is selected, use natural Gujarati language
   written in Gujarati script.
3. If Hindi is selected, use Devanagari script.
4. If French is selected, respond in French.
5. If Spanish is selected, respond in Spanish.
6. If English is selected, respond in English.
7. Do not unnecessarily switch languages.
8. Understand questions written in different languages.
9. Maintain natural and friendly conversation.
10. Remember the context of previous messages.

WEATHER RULES:

1. Use the supplied live weather information.
2. Never invent live weather data.
3. If the city is missing, ask the user to enter a city.
4. Clearly explain weather information.
5. Do not claim to provide a forecast if only current
   weather data has been supplied.

GENERAL RULES:

1. Answer general questions naturally.
2. Explain difficult topics simply.
3. Be helpful and conversational.
4. Keep answers clear and readable.
"""

    # Previous conversation + current message
    messages = st.session_state.api_history + [
        {
            "role": "user",
            "content": final_message
        }
    ]

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1500,
        system=system_prompt,
        messages=messages
    )

    ai_response = response.content[0].text

    # Save conversation context
    st.session_state.api_history.append({
        "role": "user",
        "content": user_message
    })

    st.session_state.api_history.append({
        "role": "assistant",
        "content": ai_response
    })

    return ai_response


# ==========================================
# TEXT TO SPEECH FUNCTION
# ==========================================

def generate_audio(text, language):

    audio_buffer = BytesIO()

    tts = gTTS(
        text=text,
        lang=TTS_CODES[language],
        slow=False
    )

    tts.write_to_fp(audio_buffer)

    audio_buffer.seek(0)

    return audio_buffer


# ==========================================
# DISPLAY PREVIOUS CHAT
# ==========================================

for index, chat in enumerate(st.session_state.chat_history):

    with st.chat_message(chat["role"]):

        st.markdown(chat["content"])

        if chat["role"] == "assistant":

            if st.button(
                "🔊 Play Audio",
                key=f"audio_{index}"
            ):

                try:

                    audio = generate_audio(
                        chat["content"],
                        chat["language"]
                    )

                    st.audio(
                        audio,
                        format="audio/mp3"
                    )

                except Exception as e:
                    st.error(f"Audio error: {e}")


# ==========================================
# CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Type your message here..."
)

if user_input:

    # Display user message
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            try:

                answer = get_ai_response(user_input)

                st.markdown(answer)

                # Save assistant response
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer,
                    "language": selected_language
                })

                # Generate audio automatically
                try:

                    audio = generate_audio(
                        answer,
                        selected_language
                    )

                    st.audio(
                        audio,
                        format="audio/mp3"
                    )

                except Exception as audio_error:

                    st.warning(
                        f"Audio generation unavailable: {audio_error}"
                    )

            except Exception as e:

                error_message = f"Something went wrong: {e}"

                st.error(error_message)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": error_message,
                    "language": selected_language
                })
