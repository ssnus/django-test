from __future__ import annotations

from dataclasses import dataclass

import stripe
from django.conf import settings


@dataclass(frozen=True)
class StripeCredentials:
    secret_key: str
    publishable_key: str


def get_credentials_by_currency(currency: str) -> StripeCredentials:
    normalized = (currency or "").lower()
    if normalized == "usd":
        creds = StripeCredentials(
            secret_key=settings.STRIPE_SECRET_KEY_USD,
            publishable_key=settings.STRIPE_PUBLISHABLE_KEY_USD,
        )
    elif normalized == "eur":
        creds = StripeCredentials(
            secret_key=settings.STRIPE_SECRET_KEY_EUR,
            publishable_key=settings.STRIPE_PUBLISHABLE_KEY_EUR,
        )
    else:
        raise ValueError(f"Unsupported currency: {currency}")

    if not creds.secret_key or not creds.publishable_key:
        raise ValueError(f"Stripe keypair is missing for currency '{normalized}'.")
    return creds


def get_stripe_client(currency: str) -> stripe.StripeClient:
    creds = get_credentials_by_currency(currency)
    return stripe.StripeClient(api_key=creds.secret_key)
