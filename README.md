# Dollar alert bot

Install dependencies with `pip install -r requirements.txt`, copy `.env.example` to `.env`, and fill in your Telegram bot token, chat ID, and target price in BRL. Set `BOT_TOKEN` to the token alone, without the `bot` prefix.

Run `python dollar_bot.py` to check the rate once. To monitor it regularly, schedule that command with your operating system's task scheduler. Each run sends an alert if the rate is at or below the target or the reported percentage change is at or below -1.5%. Repeated runs can send repeated alerts while either condition remains true.
