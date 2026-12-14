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
import requests
from twilio.rest import Client
from twilio.http.http_client import TwilioHttpClient

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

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
TELEGRAM_ENDPOIN = "https://api.telegram.org/bot9057616702:AAFElcScN6ltq8_gcRYNp72hirDhf97obxo/sendMessage"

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
        }
        response = requests.get(OWM_ENDPOINT, params=weather_params, timeout=REQUEST_TIMEOUT)
        
        response.raise_for_status()
        data = response.json()["list"]

# Return only the forecast blocks that predict precipitation.
def find_rainy_blocks(forecast: list[dict]) -> list[dict]:
        return [
                block for block in forecast if block['weather'][0]['id'] < PRECIPITATION_CODE_LIMIT
        ]
        
        
# Build a readable alert listing when and what kind of rain is expected
def build_message(rainy_blocks: list[dict]) -> str:
        lines = ["☔️ Rain Alert! Bring an umbrella.", ""]
        for block in rainy_blocks:
                time_utc = block['dt_txt']
                description = block['weather'][0]['description']
                temp = block['main']['temp']
                lines.append(f'• {time_utc} UTC: {description}, {temp:.0f} °C']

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

        response = requests.post(TELEGRAM_ENDPOIN, data=payload, timeout= REQUEST_TIMEOUT)
        response.raise_for_status()


try:
        forecast = get_forecast()
        rainy_blocks = find_rainy_blocks(forecast)

        if rainy_blocks:
                send_telegram_message(build_message(rainy_blocks))
                print(f"Rain expected in {len(rainy_blocks)} block(s). Alert sent")
        else:
                print("No rains expected. No alert sent.")
        return 0

except requests.RequestException as error:
        print(f'Network/API error: {type(error).__name__}: {getattr(error.response, 'status_code', 'no response')}')
        return 1






        
        
# will_rain = False
# for hour_data in data['list']:
#     weather_code = hour_data['weather'][0]['id']
#     if weather_code < 700:
#         will_rain = True

# if will_rain:
#     proxy_client = TwilioHttpClient()
#     proxy_client.session.proxies = {'https':os.environ["https_proxy"]}

        
#     client = Client(ACCOUNT_SID, AUTH_TOKEN, http_client=proxy_client)
#     message = client.messages.create(
#             body="sms_internal_alerts",
#             from_='+17372508034',
#             to="+601169791828",
#     )
#     print(message.status)



