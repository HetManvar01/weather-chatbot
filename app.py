import streamlit as st
import requests
import os
from io import BytesIO
from anthropic import Anthropic
from deep_translator import GoogleTranslator, MyMemoryTranslator
from gtts import gTTS

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Multilingual AI Weather Chatbot",
    page_icon="🌦️",
    layout="centered"
)

st.title("🌦️ AI Weather Chatbot")
st.caption("Chat in your preferred language and listen to AI responses.")

# ==========================================
# LANGUAGES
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
# API KEYS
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

if "last_language" not in st.session_state:
    st.session_state.last_language = "en"

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("⚙️ Settings")

    language_name = st.selectbox(
        "Select Language",
        list(LANGUAGES.keys())
    )

    selected_language = LANGUAGES[language_name]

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
        "Country Code",
        placeholder="Example: IN, US, GB"
    )

    st.caption("Country code is optional. Examples: IN = India, US = USA.")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.api_history = []
        st.rerun()

    st.divider()

    st.write("Supported languages:")
    st.write("🇬🇧 English")
    st.write("🇮🇳 Hindi")
    st.write("🇮🇳 Gujarati")
    st.write("🇫🇷 French")
    st.write("🇪🇸 Spanish")


# ==========================================
# TRANSLATION FUNCTION
# ==========================================

def translate_text(text, target_language):

    if target_language == "en":
        return text

    # First service: Google Translator
    try:
        result = GoogleTranslator(
            source="auto",
            target=target_language
        ).translate(text)

        if result:
            return result

    except Exception as e:
        print("Google Translator Error:", e)

    # Second service: MyMemory
    try:
        result = MyMemoryTranslator(
            source="auto",
            target=target_language
        ).translate(text)

        if result:
            return result

    except Exception as e:
        print("MyMemory Translator Error:", e)

    # Safe fallback
    return None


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
            return "City not found. Please check the city and country."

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
City: {city_name}, {country_name}
Temperature: {temperature}°C
Feels Like: {feels_like}°C
Weather: {description}
Humidity: {humidity}%
Wind Speed: {wind_speed} m/s
"""

    except requests.exceptions.HTTPError:
        return "Weather service returned an error. Check your API key and city."

    except requests.exceptions.RequestException:
        return "Unable to connect to the weather service."

    except Exception as e:
        return f"Weather error: {str(e)}"


# ==========================================
# AI RESPONSE FUNCTION
# ==========================================

def get_ai_response(user_message):

    if not anthropic_key:
        raise ValueError("Please enter your Claude API key.")

    # Translate user input into English
    english_message = translate_text(user_message, "en")

    if not english_message:
        raise RuntimeError(
            "Translation service busy. Please try again."
        )

    # Detect weather questions
    weather_keywords = [
        "weather",
        "temperature",
        "forecast",
        "rain",
        "humidity",
        "wind",
        "climate"
    ]

    weather_context = ""

    if any(
        word in english_message.lower()
        for word in weather_keywords
    ):

        if city.strip():

            weather_context = get_weather(
                city,
                country,
                weather_key
            )

        else:

            weather_context = (
                "No city was provided in the sidebar. "
                "Ask the user to enter a city and country."
            )

    final_message = english_message

    if weather_context:
        final_message += (
            "\n\nWeather information:\n"
            + weather_context
        )

    client = Anthropic(api_key=anthropic_key)

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1500,

        system="""
You are a friendly AI assistant and weather chatbot.

Instructions:
1. Answer general questions naturally.
2. Help users understand weather information.
3. Use supplied weather data for weather questions.
4. Never invent live weather data.
5. If city is missing, ask the user to provide one.
6. Keep answers simple and conversational.
7. Respond in English because the application
   will translate your response into the selected language.
""",

        messages=st.session_state.api_history + [
            {
                "role": "user",
                "content": final_message
            }
        ]
    )

    ai_response = response.content[0].text

    # Save conversation context
    st.session_state.api_history.append({
        "role": "user",
        "content": final_message
    })

    st.session_state.api_history.append({
        "role": "assistant",
        "content": ai_response
    })

    # Translate AI response
    translated_response = translate_text(
        ai_response,
        selected_language
    )

    if not translated_response:
        return (
            ai_response
            + "\n\n⚠️ Translation service is busy. "
            "This response is in English."
        )

    return translated_response


# ==========================================
# TEXT TO SPEECH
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
# DISPLAY CHAT HISTORY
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
                        selected_language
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
    "Type your message..."
)

if user_input:

    # Display user message
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate assistant response
    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            try:

                answer = get_ai_response(user_input)

                st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

                # Generate audio
                try:

                    audio = generate_audio(
                        answer,
                        selected_language
                    )

                    st.audio(
                        audio,
                        format="audio/mp3"
                    )

                except Exception as e:

                    st.warning(
                        f"Audio generation unavailable: {e}"
                    )

            except Exception as e:

                st.error(f"Error: {e}")

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": f"Error: {e}"
                })
