import sys
import streamlit as st
import os
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QFrame, QPushButton, 
                             QLineEdit, QStackedWidget, QCheckBox, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, pyqtSignal, QThread
from PyQt5.QtGui import QColor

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
    
    CURRENT = DARK # Default start

# Helper to generate the CSS string based on the current theme
def get_stylesheet():
    c = Theme.CURRENT
    return f"""
    QMainWindow {{ background-color: {c["BG"]}; }}
    QWidget {{ color: {c["TEXT"]}; font-family: Segoe UI, Sans Serif; }}
    
    /* Panel Styling */
    QFrame.panel {{ 
        background-color: {c["PANEL"]}; 
        border-radius: 15px; 
    }}
    
    /* Sidebar Styling */
    QFrame#sidebar {{ background-color: {c["PANEL"]}; border-radius: 15px; }}
    QPushButton.nav_btn {{
        background-color: transparent;
        color: {c["TEXT_SEC"]};
        border: none;
        font-size: 16px;
        text-align: left;
        padding: 15px;
    }}
    QPushButton.nav_btn:hover {{ color: {c["ACCENT"]}; }}
    QPushButton.nav_btn:checked {{ color: {c["ACCENT"]}; font-weight: bold; }}

    /* Input Field */
    QLineEdit {{
        background-color: {c["INPUT_BG"]};
        border-radius: 10px;
        padding: 10px;
        color: {c["TEXT"]};
        border: 1px solid transparent;
        font-size: 14px;
    }}
    QLineEdit:focus {{ border: 1px solid {c["ACCENT"]}; }}

    /* Typography */
    QLabel.h1 {{ font-size: 32px; font-weight: bold; }}
    QLabel.h2 {{ font-size: 48px; font-weight: bold; }}
    QLabel.sub {{ font-size: 14px; color: {c["TEXT_SEC"]}; }}
    
    /* Toggle Switch (CheckBox) styling */
    QCheckBox {{
        spacing: 10px; 
        font-size: 16px;
    }}
    QCheckBox::indicator {{
        width: 40px;
        height: 20px;
        border-radius: 10px;
        background-color: {c["TEXT_SEC"]};
    }}
    QCheckBox::indicator:checked {{
        background-color: {c["ACCENT"]};
    }}
    """

# --- STEP 2: WORKER THREAD (Keeps app responsive) ---
class WeatherWorker(QThread):
    data_downloaded = pyqtSignal(dict)
    error_occurred = pyqtSignal()

    def __init__(self, city, api_key):
        super().__init__()
        self.city = city
        self.api_key = api_key

    def run(self):
        url = f"http://api.openweathermap.org/data/2.5/weather?q={self.city}&appid={self.api_key}&units=metric"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                self.data_downloaded.emit(response.json())
            else:
                self.error_occurred.emit()
        except:
            self.error_occurred.emit()

# --- STEP 3: PAGES ---

class WeatherPage(QWidget):
    def __init__(self, api_key):
        super().__init__()
        self.api_key = api_key
        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search city...")
        self.search_input.returnPressed.connect(self.fetch_weather)
        layout.addWidget(self.search_input)

        # Weather Display Area
        self.city_area = QFrame()
        self.city_area.setProperty("class", "panel")
        city_layout = QHBoxLayout(self.city_area)
        city_layout.setContentsMargins(30,30,30,30)

        text_col = QVBoxLayout()
        self.city_name = QLabel("Start by searching...")
        self.city_name.setProperty("class", "h1")
        self.desc_label = QLabel("-")
        self.desc_label.setProperty("class", "sub")
        self.temp_label = QLabel("--°")
        self.temp_label.setProperty("class", "h2")
        
        text_col.addWidget(self.city_name)
        text_col.addWidget(self.desc_label)
        text_col.addSpacing(10)
        text_col.addWidget(self.temp_label)
        
        self.icon_label = QLabel("☀")
        self.icon_label.setStyleSheet("font-size: 100px;")
        self.icon_label.setAlignment(Qt.AlignCenter)

        city_layout.addLayout(text_col)
        city_layout.addStretch()
        city_layout.addWidget(self.icon_label)
        
        layout.addWidget(self.city_area)
        layout.addStretch() # Push everything up

    def fetch_weather(self):
        city = self.search_input.text()
        if not city:
            return
        if not self.api_key:
            self.desc_label.setText("Error: API key not configured")
            return
        self.desc_label.setText("Loading...")
        
        self.worker = WeatherWorker(city, self.api_key)
        self.worker.data_downloaded.connect(self.update_ui)
        self.worker.error_occurred.connect(lambda: self.desc_label.setText("Error"))
        self.worker.start()

    def update_ui(self, data):
        temp = int(data['main']['temp'])
        self.city_name.setText(data['name'])
        self.temp_label.setText(f"{temp}°")
        self.desc_label.setText(data['weather'][0]['description'].capitalize())
        # Update icon color dynamically
        self.icon_label.setStyleSheet(f"font-size: 100px; color: {Theme.CURRENT['ICON_COLOR']};")


class SettingsPage(QWidget):
    def __init__(self, theme_switch_callback):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)

        # Header
        header = QLabel("Settings")
        header.setProperty("class", "h1")
        layout.addWidget(header)
        layout.addSpacing(20)

        # Settings Panel
        panel = QFrame()
        panel.setProperty("class", "panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(30,30,30,30)
        
        # Theme Toggle
        self.theme_toggle = QCheckBox("Dark Mode")
        self.theme_toggle.setChecked(True)
        self.theme_toggle.toggled.connect(theme_switch_callback)
        
        panel_layout.addWidget(self.theme_toggle)
        panel_layout.addStretch()
        
        layout.addWidget(panel)
        layout.addStretch()

# --- STEP 4: SIDEBAR & MAIN WINDOW ---

class SideBar(QFrame):
    def __init__(self, navigation_callback):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(80)
        self.nav_callback = navigation_callback # Function to call when clicked
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 30, 10, 30)

        # Navigation Buttons (Icon + Index in Stack)
        # 0 = Weather Page, 1 = Settings Page
        buttons = [("☁", 0), ("⚙", 1)]
        
        for icon, index in buttons:
            btn = QPushButton(icon)
            btn.setProperty("class", "nav_btn")
            btn.setCursor(Qt.PointingHandCursor)
            # Use lambda to pass the index correctly
            btn.clicked.connect(lambda checked, idx=index: self.nav_callback(idx))
            layout.addWidget(btn)
            
        layout.addStretch()

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # Load API key from apikey.txt if present, otherwise use fallback
        key_file = os.path.join(os.path.dirname(__file__), "apikey.txt")
        api_key = ""
        try:
            with open(key_file, "r", encoding="utf-8") as f:
                api_key = f.read().strip()
        except Exception:
            api_key = ""

        self.API_KEY = api_key or "11701835c44dbad87391f18bd3106b9f"
        # Note: Consider using apikey.txt in the project root for easier updates
        
        self.resize(900, 600)
        self.setWindowTitle("Expert Weather App")

        # Main Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20,20,20,20)
        main_layout.setSpacing(20)

        # 1. The Stack (Holds our pages)
        self.stack = QStackedWidget()
        self.weather_page = WeatherPage(self.API_KEY)
        self.settings_page = SettingsPage(self.toggle_theme)
        
        self.stack.addWidget(self.weather_page)  # Index 0
        self.stack.addWidget(self.settings_page) # Index 1

        # 2. Sidebar (Controls the stack)
        self.sidebar = SideBar(self.switch_page)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stack)
        
        # Apply Initial Theme
        self.apply_styles()

    def switch_page(self, index):
        self.stack.setCurrentIndex(index)

    def toggle_theme(self, is_dark):
        # Update the Theme.CURRENT reference
        Theme.CURRENT = Theme.DARK if is_dark else Theme.LIGHT
        
        # Update Text on the switch
        self.settings_page.theme_toggle.setText("Dark Mode" if is_dark else "Light Mode")
        
        # Re-apply styles to the whole app
        self.apply_styles()

    def apply_styles(self):
        # This reloads the QSS for the entire application
        app = QApplication.instance()
        app.setStyleSheet(get_stylesheet())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    window.show()
    sys.exit(app.exec_())

