"""
Rain Alert
==========

Checks the OpenWeatherMap 5-day / 3-hour forecast for a fixed location and
sends a Telegram message if rain (or other precipitation) is expected in
the next 12 hours.

Designed to run on a schedule via GitHub Actions, but works locally too.

Required environment variables:
    OWM_API_KEY         - OpenWeatherMap API key
    TELEGRAM_BOT_TOKEN  - Bot token from @BotFather
    TELEGRAM_CHAT_ID    - Your Telegram chat ID (where alerts are sent)
"""

import os
import sys
import requests
from datetime import datetime, timedelta, timezone


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
# Convert time to Malaysia time
MALAYSIA_TZ = timezone(timedelta(hours=8))
OWM_API_KEY = os.environ["OWM_API_KEY"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
# ACCOUNT_SID = os.environ["ACCOUNT_SID"]
# AUTH_TOKEN = os.environ["AUTH_TOKEN"]

# Location to monitor (currently Alor Setar, Kedah, Malaysia).
MY_LAT = 6.121070
MY_LON = 100.369797


# Number of 3-hour forecast blocks to check. 4 blocks = the next 12 hours.
FORECAST_BLOCKS = 5

# API endpoints.
OWM_ENDPOINT = "https://api.openweathermap.org/data/2.5/forecast"
TELEGRAM_ENDPOINT = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

# Stop a hung network call from blocking the workflow forever (seconds).
REQUEST_TIMEOUT = 15

# OpenWeatherMap condition codes (https://openweathermap.org/weather-conditions):
#   2xx Thunderstorm | 3xx Drizzle | 5xx Rain | 6xx Snow | 7xx Atmosphere | 800 Clear | 80x Clouds
# Any code below 700 means some kind of precipitation.
PRECIPITATION_CODE_LIMIT = 700


# Return A list of forecast entries, one per 3-hour block.
def get_forecast() -> list[dict]:
    weather_params = {
        'lat': MY_LAT,
        'lon': MY_LON,
        'appid': OWM_API_KEY,
        "cnt": FORECAST_BLOCKS,
        "units": "metric",
    }
    response = requests.get(OWM_ENDPOINT, params=weather_params, timeout=REQUEST_TIMEOUT)

    response.raise_for_status()
    data = response.json()["list"]
    return data


# Return only the forecast blocks that predict precipitation.
def find_rainy_blocks(forecast: list[dict]) -> list[dict]:
    return [
        block for block in forecast if block['weather'][0]['id'] < PRECIPITATION_CODE_LIMIT
    ]


# Build a readable alert listing when and what kind of rain is expected
def build_message(rainy_blocks: list[dict]) -> str:
    lines = ["☔️ Rain Alert! Bring an umbrella.", ""]
    for block in rainy_blocks:
        dt_myt = datetime.fromtimestamp(block['dt'], tz=MALAYSIA_TZ)
        time_myt = dt_myt.strftime("%d %b, %I:%M %p")
        description = block['weather'][0]['description']
        temp = block['main']['temp']
        lines.append(f'• {time_myt} UTC: {description}, {temp:.0f} °C')

    return "\n".join(lines)

# ---------------------------------------------------------------------------
# Telegram
# ---------------------------------------------------------------------------

# Send a text message to the configured Telegram chat.
def send_telegram_message(text):
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
    }

    response = requests.post(TELEGRAM_ENDPOINT, data=payload, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

try:
    forecast = get_forecast()
    rainy_blocks = find_rainy_blocks(forecast)

    if rainy_blocks:
        send_telegram_message(build_message(rainy_blocks))
        print(f"Rain expected in {len(rainy_blocks)} block(s). Alert sent")
    else:
        print("No rains expected. No alert sent.")

except requests.RequestException as error:
    status = getattr(error.response, "status_code", "no response")
    print(f"Telegram error ({type(error).__name__}): HTTP {status}")
    sys.exit(1) 
