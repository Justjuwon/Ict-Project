import os
import requests
import streamlit as st

# Read API key from apikey.txt or use fallback
KEY_FILE = os.path.join(os.path.dirname(__file__), "apikey.txt")
DEFAULT_KEY = "11701835c44dbad87391f18bd3106b9f"

def load_api_key():
    try:
        with open(KEY_FILE, "r", encoding="utf-8") as f:
            v = f.read().strip()
            return v if v else DEFAULT_KEY
    except Exception:
        return DEFAULT_KEY

API_KEY = load_api_key()

st.set_page_config(page_title="Expert Weather (Streamlit)", layout="centered")

st.title("Expert Weather")

col1, col2 = st.columns([3, 1])
with col2:
    dark = st.checkbox("Dark mode", value=True)

if dark:
    st.markdown(
        """
        <style>
        .stApp { background-color: #0B131E; color: #FFFFFF; }
        .stButton>button { background-color: #0095FF; }
        </style>
        """,
        unsafe_allow_html=True,
    )

city = st.text_input("Search city", value="", placeholder="Type a city and press Enter")

def get_weather(city_name: str, api_key: str):
    url = (
        f"http://api.openweathermap.org/data/2.5/weather?q={city_name}"
        f"&appid={api_key}&units=metric"
    )
    try:
        r = requests.get(url, timeout=8)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def weather_emoji(main: str):
    m = main.lower()
    if "cloud" in m:
        return "☁️"
    if "clear" in m:
        return "☀️"
    if "rain" in m or "drizzle" in m:
        return "🌧️"
    if "snow" in m:
        return "❄️"
    if "thunder" in m:
        return "⛈️"
    if "mist" in m or "fog" in m:
        return "🌫️"
    return "🔆"

if city:
    with st.spinner("Fetching weather..."):
        data = get_weather(city, API_KEY)

    if data.get("error"):
        st.error(f"Error fetching data: {data['error']}")
    elif data.get("cod") and int(data.get("cod", 0)) != 200:
        msg = data.get("message", "Unknown error")
        st.error(f"API error: {msg}")
    else:
        name = data.get("name", "-")
        desc = data.get("weather", [{}])[0].get("description", "-").capitalize()
        main = data.get("weather", [{}])[0].get("main", "")
        temp = data.get("main", {}).get("temp")

        emoji = weather_emoji(main)

        st.subheader(f"{name} {emoji}")
        st.write(f"**{temp}°C**")
        st.write(desc)

        # Show raw JSON (collapsible)
        with st.expander("Raw data"):
            st.json(data)

else:
    st.info("Enter a city to fetch current weather.")

st.markdown("---")
st.caption("Reads API key from `apikey.txt` in project folder or uses a fallback key.")
