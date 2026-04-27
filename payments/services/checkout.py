from __future__ import annotations

import stripe

from payments.models import Item, Order
from payments.services.stripe_client import get_stripe_client


class PaymentServiceError(Exception):
    pass


def _item_to_line_item(item: Item) -> dict:
    return {
        "price_data": {
            "currency": item.currency,
            "unit_amount": item.price,
            "product_data": {
                "name": item.name,
                "description": item.description,
            },
        },
        "quantity": 1,
    }


def _build_order_line_items(order: Order) -> list[dict]:
    return [_item_to_line_item(item) for item in order.items.all()]


def _build_discounts(order: Order, client: stripe.StripeClient) -> list[dict]:
    if not order.discount:
        return []
    if order.discount.stripe_coupon_id:
        return [{"coupon": order.discount.stripe_coupon_id}]
    coupon = client.coupons.create(
        params={
            "percent_off": float(order.discount.percent_off),
            "duration": "once",
            "name": order.discount.name,
        }
    )
    order.discount.stripe_coupon_id = coupon.id
    order.discount.save(update_fields=["stripe_coupon_id"])
    return [{"coupon": coupon.id}]


def _build_tax_rates(order: Order, client: stripe.StripeClient) -> list[str]:
    if not order.tax:
        return []
    if order.tax.stripe_tax_rate_id:
        return [order.tax.stripe_tax_rate_id]

    tax_rate = client.tax_rates.create(
        params={
            "display_name": order.tax.name,
            "inclusive": order.tax.inclusive,
            "percentage": float(order.tax.percentage),
        }
    )
    return [tax_rate.id]


def create_item_checkout_session(item: Item, success_url: str, cancel_url: str) -> str:
    session = _create_item_checkout_session(item, success_url, cancel_url)
    return session.id


def create_item_checkout_session_url(item: Item, success_url: str, cancel_url: str) -> str:
    session = _create_item_checkout_session(item, success_url, cancel_url)
    if not session.url:
        raise PaymentServiceError("Stripe session URL is missing.")
    return session.url


def _create_item_checkout_session(item: Item, success_url: str, cancel_url: str):
    client = get_stripe_client(item.currency)
    session = client.checkout.sessions.create(
        params={
            "mode": "payment",
            "line_items": [_item_to_line_item(item)],
            "success_url": success_url,
            "cancel_url": cancel_url,
        }
    )
    return session


def create_order_checkout_session(order: Order, success_url: str, cancel_url: str) -> str:
    if not order.items.exists():
        raise PaymentServiceError("Order has no items.")
    if not order.currency:
        raise PaymentServiceError("Order currency is undefined.")

    client = get_stripe_client(order.currency)
    line_items = _build_order_line_items(order)
    tax_rates = _build_tax_rates(order, client)
    for line_item in line_items:
        if tax_rates:
            line_item["tax_rates"] = tax_rates

    session = client.checkout.sessions.create(
        params={
            "mode": "payment",
            "line_items": line_items,
            "discounts": _build_discounts(order, client),
            "success_url": success_url,
            "cancel_url": cancel_url,
        }
    )
    return session.id


def create_item_payment_intent(item: Item) -> str:
    client = get_stripe_client(item.currency)
    intent = client.payment_intents.create(
        params={
            "amount": item.price,
            "currency": item.currency,
            "description": item.description or item.name,
            "automatic_payment_methods": {"enabled": True},
        }
    )
    return intent.client_secret
