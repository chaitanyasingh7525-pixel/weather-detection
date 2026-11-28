import requests
import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Weather Detection", page_icon="🌦️", layout="centered")
st.title("🌦️ Weather Detection")
st.write("Check current weather and a 5-day forecast for any city.")

city = st.text_input("Enter city name", placeholder="e.g. Lucknow")
units = st.radio("Temperature unit", ["Celsius (°C)", "Fahrenheit (°F)"], horizontal=True)
unit_code = "celsius" if units.startswith("Celsius") else "fahrenheit"
unit_symbol = "°C" if unit_code == "celsius" else "°F"

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle",
    53: "Moderate drizzle", 55: "Dense drizzle", 56: "Freezing drizzle",
    57: "Dense freezing drizzle", 61: "Slight rain", 63: "Moderate rain",
    65: "Heavy rain", 66: "Freezing rain", 67: "Heavy freezing rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    77: "Snow grains", 80: "Rain showers", 81: "Moderate rain showers",
    82: "Violent rain showers", 85: "Snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Heavy thunderstorm with hail"
}

@st.cache_data(ttl=600, show_spinner=False)
def get_weather(place, temperature_unit):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo = requests.get(geo_url, params={"name": place, "count": 1, "language": "en", "format": "json"}, timeout=15)
    geo.raise_for_status()
    matches = geo.json().get("results", [])
    if not matches:
        return None
    loc = matches[0]
    weather_url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": loc["latitude"], "longitude": loc["longitude"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "forecast_days": 5, "timezone": "auto", "temperature_unit": temperature_unit
    }
    response = requests.get(weather_url, params=params, timeout=15)
    response.raise_for_status()
    return loc, response.json()

if st.button("Detect Weather", type="primary", disabled=not city.strip()):
    try:
        with st.spinner("Getting weather information..."):
            result = get_weather(city.strip(), unit_code)
        if result is None:
            st.error("City not found. Check the spelling and try again.")
        else:
            loc, data = result
            current = data["current"]
            st.subheader(f'{loc["name"]}, {loc.get("admin1", "")} {loc.get("country", "")}')
            st.caption(f'Updated: {current["time"].replace("T", " ")}')
            st.metric("Temperature", f'{current["temperature_2m"]}{unit_symbol}',
                      f'Feels like {current["apparent_temperature"]}{unit_symbol}')
            a, b, c = st.columns(3)
            a.metric("Condition", WEATHER_CODES.get(current["weather_code"], "Unknown"))
            b.metric("Humidity", f'{current["relative_humidity_2m"]}%')
            c.metric("Wind speed", f'{current["wind_speed_10m"]} km/h')
            st.subheader("5-day forecast")
            daily = data["daily"]
            for i, date in enumerate(daily["time"]):
                with st.container(border=True):
                    left, mid, right = st.columns([1.2, 2, 1.5])
                    left.write(datetime.fromisoformat(date).strftime("%a, %d %b"))
                    mid.write(WEATHER_CODES.get(daily["weather_code"][i], "Unknown"))
                    right.write(f'{daily["temperature_2m_min"][i]}° / {daily["temperature_2m_max"][i]}°')
                    st.caption(f'Max. precipitation chance: {daily["precipitation_probability_max"][i]}%')
    except requests.RequestException as exc:
        st.error(f"Could not connect to the weather service: {exc}")
    except (KeyError, ValueError, TypeError) as exc:
        st.error(f"Unexpected weather data format: {exc}")

st.caption("Weather data provided by Open-Meteo. An internet connection is required.")
