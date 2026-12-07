import os
from decimal import Decimal

import requests
from dotenv import load_dotenv

from errors import QuoteError

# Read the .env file, so the API key stays out of the code and out of Git
load_dotenv()
exchange_key = os.getenv("EXCHANGE_API_KEY")


def get_exchange_rate(base_currency, target_currency):
    """Return how much 1 unit of base_currency is worth in target_currency."""
    # Without a key the request is pointless: stop before sending it
    if not exchange_key:
        raise QuoteError("EXCHANGE_API_KEY is missing: add it to the .env file.")

    try:
        response = requests.get(
            url=f"https://v6.exchangerate-api.com/v6/latest/{base_currency}",
            # Bearer token: the key travels in a header, not in the URL
            headers={"Authorization": f"Bearer {exchange_key}"},
            # Seconds to wait for an answer before giving up
            timeout=30
        )
        data = response.json()
    # RequestException covers no network, timeout and a reply that is not JSON
    except requests.exceptions.RequestException as e:
        raise QuoteError(
            "Could not get the exchange rate: check your connection and try again."
        ) from e

    # The server answered, but refused the request (e.g. "invalid-key")
    if data.get("result") != "success":
        reason = data.get("error-type", "unknown error")
        raise QuoteError(f"The exchange rate service returned an error: {reason}.")

    if target_currency not in data["conversion_rates"]:
        raise QuoteError(f"Unknown target currency: {target_currency}.")

    # The rate arrives as a float: going through str() avoids the extra
    # digits that Decimal(float) would copy
    return Decimal(str(data["conversion_rates"][target_currency]))


if __name__ == "__main__":
    # Quick manual test: runs only when this file is launched directly
    print(get_exchange_rate("EUR", "USD"))
