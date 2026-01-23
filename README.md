# Expert Weather (Streamlit)

This is a Streamlit version of the original `Weather_1.py` PyQt app.

Quick start (Windows, using the project's venv):

```powershell
Set-Location "C:\Users\DELL\Desktop\ICT325 Project"
# Activate the venv if you have one (if not, create it first)
.\.venv\Scripts\Activate
pip install -r requirements.txt
streamlit run app_streamlit.py
```

Notes:
- The app reads `apikey.txt` in the project folder for the OpenWeatherMap API key. If missing, a built-in fallback key is used.
- Use the search box to query city weather.
