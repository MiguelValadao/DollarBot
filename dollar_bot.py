"""Check the USD/BRL rate once and send a Telegram alert when warranted."""

import math
import os
import sys
import time

import requests
from dotenv import load_dotenv


def check_status(response, service):
    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        raise ValueError(f"{service} returned HTTP {response.status_code}") from exc


def fetch_quote():
    api_key = os.getenv("AWESOMEAPI_KEY", "").strip()
    url = "https://economia.awesomeapi.com.br/json/last/USD-BRL"
    headers = {"x-api-key": api_key} if api_key else {}
    for attempt in range(3):
        response = requests.get(url, headers=headers, timeout=100)
        if response.status_code != 429 or attempt == 2:
            check_status(response, "AwesomeAPI")
            return response
        retry_after = response.headers.get("Retry-After")
        if retry_after is not None:
            if not retry_after.isdigit() or int(retry_after) > 60:
                raise ValueError("AwesomeAPI rate limited the request; retry later")
            delay = max(1, int(retry_after))
        else:
            delay = 15 * (attempt + 1)
        print(f"AwesomeAPI rate limited the request; retrying in {delay} seconds.", file=sys.stderr)
        time.sleep(delay)


def main():
    load_dotenv()
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    chat_id = os.getenv("CHAT_ID", "").strip()
    if not bot_token or not chat_id:
        raise ValueError("BOT_TOKEN and CHAT_ID must be set in the environment or .env")
    try:
        target_price = float(os.getenv("TARGET_PRICE", ""))
    except ValueError as exc:
        raise ValueError("TARGET_PRICE must be a positive number") from exc
    if not math.isfinite(target_price) or target_price <= 0:
        raise ValueError("TARGET_PRICE must be a positive number")

    response = fetch_quote()
    try:
        quote = response.json()["USDBRL"]
        current_rate = float(quote["bid"])
        pct_change = float(quote["pctChange"])
        if not math.isfinite(current_rate) or current_rate <= 0 or not math.isfinite(pct_change):
            raise ValueError("Invalid rate")
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError("AwesomeAPI returned an invalid USD/BRL quote") from exc

    if current_rate <= target_price or pct_change <= -1.5:
        msg = (
            f"💵 *Dollar Buy Alert!*\n"
            f"Current USD/BRL: *R$ {current_rate:.4f}*\n"
            f"Change: {pct_change}%\n"
            f"Target was: R$ {target_price:.2f}"
        )
        response = requests.post(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            json={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"},
            timeout=100,
        )
        check_status(response, "Telegram")
        try:
            if response.json().get("ok") is not True:
                raise ValueError("Telegram rejected the alert")
        except (AttributeError, ValueError) as exc:
            raise ValueError("Telegram returned an invalid or unsuccessful response") from exc
    elif time.localtime().tm_hour == 17 and time.localtime().tm_min == 30:
        msg = (
            f"💵 *Today's Update*\n"
            f"Current USD/BRL: *R$ {current_rate:.4f}*\n"
            f"Change: {pct_change}%\n"
            f"Target was: R$ {target_price:.2f}"
        )
        response = requests.post(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            json={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"},
            timeout=100,
        )
        check_status(response, "Telegram")
        try:
            if response.json().get("ok") is not True:
                raise ValueError("Telegram rejected the alert")
        except (AttributeError, ValueError) as exc:
            raise ValueError("Telegram returned an invalid or unsuccessful response") from exc

if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, ValueError) as exc:
        # Requests exceptions can include the Telegram URL, which contains the token.
        print(f"Bot failed: {type(exc).__name__}", file=sys.stderr)
        if isinstance(exc, ValueError):
            print(str(exc), file=sys.stderr)
        sys.exit(1)
