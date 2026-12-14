# ☔ Rain Alert

A small Python script that checks the weather forecast every morning and
sends a **Telegram message** if rain is expected in the next 15 hours.
It runs automatically and for free on **GitHub Actions**.

## How it works

1. GitHub Actions starts the script every day at 07:00 Malaysia time.
2. The script asks the [OpenWeatherMap](https://openweathermap.org/forecast5)
   API for the next 5 forecast blocks (3 hours each = 15 hours).
3. If any block has a weather code below 700 (thunderstorm, drizzle, rain,
   snow), it sends a Telegram message listing when and what to expect.
4. If no rain is expected, nothing is sent.

## Project structure

```
rain_alert/
├── main.py                      # The rain alert script
├── requirements.txt             # Python dependencies
├── README.md                    # This file
└── .github/workflows/
    ├── rain_alert.yml           # Daily scheduled run
    └── test_setup.yml           # Manual check that secrets & files exist
```

## Setup

### 1. Get an OpenWeatherMap API key
Sign up at https://openweathermap.org/api and copy your key from
*My API keys*. New keys can take up to 2 hours to start working.

### 2. Create a Telegram bot
1. In Telegram, message **@BotFather** → send `/newbot` → follow the prompts.
2. Copy the **bot token** it gives you.
3. Open your new bot and press **Start**.
4. Visit `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` and copy the
   number in `"chat":{"id": ... }`. This is your **chat ID**.

### 3. Add GitHub secrets
Go to **Settings → Secrets and variables → Actions → New repository secret**:

| Secret name          | Value                          |
|----------------------|--------------------------------|
| `OWM_API_KEY`        | Your OpenWeatherMap API key    |
| `TELEGRAM_BOT_TOKEN` | Token from @BotFather          |
| `TELEGRAM_CHAT_ID`   | Your chat ID from step 2       |

### 4. Test it
Go to **Actions → Rain Alert → Run workflow**.

## Configuration

Edit the constants at the top of `main.py`:

| Constant                   | Default        | Meaning                                    |
|----------------------------|----------------|--------------------------------------------|
| `MY_LAT`, `MY_LON`         | Alor Setar     | Location to check                          |
| `FORECAST_BLOCKS`          | `5`            | Number of 3-hour blocks (5 = 15 hours)     |
| `PRECIPITATION_CODE_LIMIT` | `700`          | Use `600` to ignore snow                   |

To change the time, edit the `cron` line in `.github/workflows/rain_alert.yml`.
**Cron uses UTC:** Malaysia time − 8 hours.

## Running locally

```bash
pip install -r requirements.txt
export OWM_API_KEY="your_key"
export TELEGRAM_BOT_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_chat_id"
python main.py
```

Never commit your keys to the repository.

## Troubleshooting

| Error                                  | Cause / fix                                                   |
|----------------------------------------|---------------------------------------------------------------|
| `KeyError: 'OWM_API_KEY'`              | Secret missing, or not passed via `env:` in the workflow step |
| `401` from OpenWeatherMap              | Wrong or not-yet-active API key                               |
| `401` from Telegram                    | Wrong bot token                                               |
| `400` from Telegram ("chat not found") | Wrong chat ID, or you haven't pressed **Start** on the bot    |
| Workflow stopped running               | GitHub disables schedules after 60 days of inactivity. Re-enable it in the Actions tab or push a commit |

## License
MIT
