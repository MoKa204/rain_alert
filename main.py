import os
import requests
from twilio.rest import Client
from twilio.http.http_client import TwilioHttpClient

OWM_API_KEY = os.environ.get("OWM_API_KEY")
ACCOUNT_SID = os.environ.get("ACCOUNT_SID")
AUTH_TOKEN = os.environ.get("AUTH_TOKEN")
MY_LAT = 6.121070
MY_LON = 100.369797


weather_params = {
        'lat': MY_LAT,
        'lon': MY_LON,
        'appid': KEY,
        "cnt": 4,
}
response = requests.get(url="https://api.openweathermap.org/data/2.5/forecast", params=weather_params)

response.raise_for_status()
data = response.json()

will_rain = False
for hour_data in data['list']:
    weather_code = hour_data['weather'][0]['id']
    if weather_code < 700:
        will_rain = True

if will_rain:
    proxy_client = TwilioHttpClient()
    proxy_client.session.proxies = {'https':os.environ["https_proxy"]}

        
    client = Client(account_id, auth_token, http_client=proxy_client)
    message = client.messages.create(
            body="sms_internal_alerts",
            from_='+17372508034',
            to="+601169791828",
    )
    print(message.status)



