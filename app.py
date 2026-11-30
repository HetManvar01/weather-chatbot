import streamlit as st
import requests
import os
import re
from anthropic import Anthropic
from deep_translator import GoogleTranslator, MyMemoryTranslator
from gtts import gTTS
from io import BytesIO

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Multilingual Weather Chatbot",
    page_icon="🌦️",
    layout="centered"
)

st.title("🌦️ Multilingual Weather Chatbot")
st.caption("Chat naturally, check weather and listen to replies in your language.")

# --------------------------------------------------
# LANGUAGE SETTINGS
# --------------------------------------------------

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

# --------------------------------------------------
# API CONFIGURATION
# --------------------------------------------------

def get_secret(key):
    try:
        return st.secrets.get(key, "")
    except Exception:
        return os.getenv(key, "")


with st.sidebar:
    st.header("⚙️ Settings")

    language_name = st.selectbox(
        "Choose your language",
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

    st.markdown("### About")
    st.write("• Multilingual AI conversation")
    st.write("• Live weather information")
    st.write("• Text translation")
    st.write("• Text-to-speech audio")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.api_history = []
        st.rerun()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "api_history" not in st.session_state:
    st.session_state.api_history = []


# --------------------------------------------------
# TRANSLATION FUNCTION
# --------------------------------------------------

def translate_text(text, target_language):

    if target_language == "en":
        return text

    try:
        translated = GoogleTranslator(
            source="auto",
            target=target_language
        ).translate(text)

        if translated:
            return translated

    except Exception:
        pass

    try:
        translated = MyMemoryTranslator(
            source="en",
            target=target_language
        ).translate(text)

        if translated:
            return translated

    except Exception:
        pass

    raise RuntimeError(
        "Translation services are unavailable. Please try again."
    )


# --------------------------------------------------
# WEATHER FUNCTION
# --------------------------------------------------

def get_weather(city, api_key):

    if not api_key:
        return "Weather API key is missing."

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        data = response.json()

        if response.status_code != 200:
            return f"Weather API error: {data.get('message', 'Unknown error')}"

        temperature = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        description = data["weather"][0]["description"]
        wind_speed = data["wind"]["speed"]
        city_name = data["name"]
        country = data["sys"]["country"]

        weather_report = f"""
        City: {city_name}, {country}
        Temperature: {temperature}°C
        Feels like: {feels_like}°C
        Weather condition: {description}
        Humidity: {humidity}%
        Wind speed: {wind_speed} m/s
        """

        return weather_report

    except requests.exceptions.RequestException:
        return "Unable to connect to the weather service."

    except Exception as e:
        return f"Weather error: {str(e)}"


# --------------------------------------------------
# CITY EXTRACTION
# --------------------------------------------------

def extract_city(text):

    patterns = [
        r"\bweather\s+(?:in|at|for)\s+([a-zA-Z\s,]+?)(?:\?|\.|$)",
        r"\btemperature\s+(?:in|at|for)\s+([a-zA-Z\s,]+?)(?:\?|\.|$)",
        r"\bforecast\s+(?:in|for|at)\s+([a-zA-Z\s,]+?)(?:\?|\.|$)",
        r"\b(?:in|at)\s+([a-zA-Z\s]+?)\s+(?:weather|temperature)\b"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).strip()

    return None


# --------------------------------------------------
# CLAUDE AI RESPONSE
# --------------------------------------------------

def get_ai_response(user_message, anthropic_key, weather_key):

    if not anthropic_key:
        raise ValueError("Please enter your Claude API key in the sidebar.")

    # Convert user's message into English for processing
    english_message = translate_text(user_message, "en")

    # Detect weather-related questions
    weather_keywords = [
        "weather",
        "temperature",
        "forecast",
        "rain",
        "climate"
    ]

    weather_context = ""

    if any(word in english_message.lower() for word in weather_keywords):

        city = extract_city(english_message)

        if city:
            weather_context = get_weather(city, weather_key)

        else:
            weather_context = (
                "The user has asked about weather but has not "
                "provided a city. Ask them which city they mean."
            )

    # Add live weather data to the question
    final_message = english_message

    if weather_context:
        final_message += (
            "\n\nLIVE WEATHER INFORMATION:\n"
            + weather_context
            + "\nUse this data when answering weather questions."
        )

    client = Anthropic(api_key=anthropic_key)

    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=1500,
        system="""
You are a friendly multilingual AI weather assistant.

Your responsibilities:
1. Answer general questions naturally.
2. Help users understand weather information.
3. Use provided live weather data when available.
4. Never invent live weather information.
5. If the city is missing, ask the user for the city.
6. Keep answers clear, helpful and conversational.
7. The application will translate your English response
   into the user's selected language.
8. Return your response in English.
""",
        messages=st.session_state.api_history + [
            {
                "role": "user",
                "content": final_message
            }
        ]
    )

    ai_response = response.content[0].text

    # Save English conversation for future context
    st.session_state.api_history.append({
        "role": "user",
        "content": final_message
    })

    st.session_state.api_history.append({
        "role": "assistant",
        "content": ai_response
    })

    # Translate answer into selected language
    translated_response = translate_text(
        ai_response,
        selected_language
    )

    return translated_response


# --------------------------------------------------
# TEXT TO SPEECH FUNCTION
# --------------------------------------------------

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


# --------------------------------------------------
# DISPLAY OLD CHAT HISTORY
# --------------------------------------------------

for index, chat in enumerate(st.session_state.chat_history):

    with st.chat_message(chat["role"]):

        st.markdown(chat["content"])

        if chat["role"] == "assistant":

            if st.button(
                "🔊 Listen",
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
                    st.error(f"Audio generation failed: {e}")


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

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

        with st.spinner("Thinking..."):

            try:
                answer = get_ai_response(
                    user_input,
                    anthropic_key,
                    weather_key
                )

                st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

                # Audio generation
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
                        f"Audio unavailable: {audio_error}"
                    )

            except Exception as e:

                error_message = f"Sorry, something went wrong: {e}"

                st.error(error_message)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": error_message
                })
