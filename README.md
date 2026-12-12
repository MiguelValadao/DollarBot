# Dollar alert bot

Install dependencies with `pip install -r requirements.txt`, copy `.env.example` to `.env`, and fill in your Telegram bot token, chat ID, and target price in BRL. Set `BOT_TOKEN` to the token alone, without the `bot` prefix.

Run `python dollar_bot.py` to check the rate once. To monitor it regularly, schedule that command with your operating system's task scheduler. Each run sends an alert if the rate is at or below the target or the reported percentage change is at or below -1.5%. Repeated runs can send repeated alerts while either condition remains true.

The included GitHub Actions workflow also checks every 15 minutes and can be started manually. In the repository's Actions secrets, set `BOT_TOKEN`, `CHAT_ID`, and `TARGET_PRICE`. Scheduled runs may be delayed by GitHub Actions.

If AwesomeAPI returns HTTP 429, register for an API key at AwesomeAPI and add it as the `AWESOMEAPI_KEY` GitHub Actions secret (or set it in your local `.env`). The key is optional, but authenticated requests may have different limits. See https://docs.awesomeapi.com.br/instrucoes-api-key for current details.
