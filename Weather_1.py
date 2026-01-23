import os
import requests
import streamlit as st

# --- STEP 1: THEME CONFIGURATION ---
class Theme:
    # We define two color palettes
    DARK = {
        "BG": "#0B131E",
        "PANEL": "#202B3B",
        "TEXT": "#FFFFFF",
        "TEXT_SEC": "#9399A2",
        "ACCENT": "#0095FF",
        "INPUT_BG": "#202B3B",
        "ICON_COLOR": "#FFD700"
    }
    
    LIGHT = {
        "BG": "#F0F2F5",
        "PANEL": "#FFFFFF",
        "TEXT": "#333333",
        "TEXT_SEC": "#666666",
        "ACCENT": "#0095FF",
        "INPUT_BG": "#E4E6EB",
        "ICON_COLOR": "#FF8800"
    }
    
    CURRENT = DARK  # Default start

# --- STEP 2: LOAD API KEY ---
def load_api_key():
    key_file = os.path.join(os.path.dirname(__file__), "apikey.txt")
    try:
        with open(key_file, "r", encoding="utf-8") as f:
            api_key = f.read().strip()
            return api_key or "11701835c44dbad87391f18bd3106b9f"
    except Exception:
        return "11701835c44dbad87391f18bd3106b9f"

API_KEY = load_api_key()

# --- STEP 3: WEATHER FETCH FUNCTION ---
def get_weather(city_name: str, api_key: str):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={api_key}&units=metric"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

# --- STEP 4: WEATHER EMOJI FUNCTION ---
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

# --- STEP 5: MAIN APP ---
def main():
    st.set_page_config(page_title="Expert Weather App", layout="wide")
    
    # Sidebar
    with st.sidebar:
        st.title("Navigation")
        page = st.radio("Go to", ["Weather", "Settings"])
    
    # Theme toggle in sidebar
    with st.sidebar:
        dark_mode = st.checkbox("Dark Mode", value=True)
        if dark_mode:
            Theme.CURRENT = Theme.DARK
            st.markdown(
                """
                <style>
                .stApp { background-color: #0B131E; color: #FFFFFF; }
                .stButton>button { background-color: #0095FF; color: white; }
                .stTextInput>div>div>input { background-color: #202B3B; color: #FFFFFF; border: 1px solid #0095FF; }
                </style>
                """,
                unsafe_allow_html=True,
            )
        else:
            Theme.CURRENT = Theme.LIGHT
            st.markdown(
                """
                <style>
                .stApp { background-color: #F0F2F5; color: #333333; }
                .stButton>button { background-color: #0095FF; color: white; }
                .stTextInput>div>div>input { background-color: #E4E6EB; color: #333333; }
                </style>
                """,
                unsafe_allow_html=True,
            )
    
    if page == "Weather":
        st.title("Weather")
        
        city = st.text_input("Search city", placeholder="Enter city name")
        
        if city:
            with st.spinner("Fetching weather..."):
                data = get_weather(city, API_KEY)
            
            if "error" in data:
                st.error(f"Error: {data['error']}")
            elif data.get("cod") != 200:
                st.error(f"API Error: {data.get('message', 'Unknown error')}")
            else:
                name = data.get("name", "Unknown")
                desc = data.get("weather", [{}])[0].get("description", "").capitalize()
                main = data.get("weather", [{}])[0].get("main", "")
                temp = data.get("main", {}).get("temp", "--")
                
                emoji = weather_emoji(main)
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.subheader(f"{name}")
                    st.write(f"**{temp}°C**")
                    st.write(desc)
                with col2:
                    st.markdown(f"<h1 style='text-align: center;'>{emoji}</h1>", unsafe_allow_html=True)
                
                with st.expander("Raw Data"):
                    st.json(data)
        else:
            st.info("Enter a city to get weather information.")
    
    elif page == "Settings":
        st.title("Settings")
        st.write("API Key loaded from apikey.txt or fallback used.")
        st.write(f"Current API Key: {'Loaded' if API_KEY != '11701835c44dbad87391f18bd3106b9f' else 'Fallback'}")

if __name__ == "__main__":
    main()
