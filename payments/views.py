from decimal import Decimal

import stripe
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET

from payments.models import Item, Order
from payments.services.checkout import (
    PaymentServiceError,
    create_item_checkout_session,
    create_item_payment_intent,
    create_order_checkout_session,
)
from payments.services.stripe_client import get_credentials_by_currency


def _error_response(exc: Exception) -> JsonResponse:
    if isinstance(exc, stripe.StripeError):
        return JsonResponse({"error": "Stripe request failed."}, status=400)
    return JsonResponse({"error": str(exc)}, status=400)


def _checkout_urls(request) -> tuple[str, str]:
    success_url = request.build_absolute_uri("/success")
    cancel_url = request.build_absolute_uri("/cancel")
    return success_url, cancel_url


@require_GET
def checkout_redirect(request):
    item = Item.objects.order_by("id").first()
    if not item:
        return JsonResponse({"error": "No items available for checkout."}, status=404)
    return redirect("item-detail", item_id=item.id)


@require_GET
def item_detail(request, item_id: int):
    item = get_object_or_404(Item, pk=item_id)
    display_price = f"{(Decimal(item.price) / Decimal('100')):.2f}"
    try:
        publishable_key = get_credentials_by_currency(item.currency).publishable_key
    except ValueError:
        publishable_key = ""
    return render(
        request,
        "payments/item_detail.html",
        {
            "item": item,
            "display_price": display_price,
            "stripe_publishable_key": publishable_key,
        },
    )


@require_GET
def buy_item(request, item_id: int):
    item = get_object_or_404(Item, pk=item_id)
    success_url, cancel_url = _checkout_urls(request)
    try:
        session_id = create_item_checkout_session(item, success_url, cancel_url)
    except (PaymentServiceError, stripe.StripeError, ValueError) as exc:
        return _error_response(exc)
    return JsonResponse({"id": session_id})


@require_GET
def buy_order(request, order_id: int):
    order = get_object_or_404(Order, pk=order_id)
    success_url, cancel_url = _checkout_urls(request)
    try:
        session_id = create_order_checkout_session(order, success_url, cancel_url)
    except (PaymentServiceError, stripe.StripeError, ValueError) as exc:
        return _error_response(exc)
    return JsonResponse({"id": session_id})


@require_GET
def create_payment_intent(request, item_id: int):
    item = get_object_or_404(Item, pk=item_id)
    try:
        client_secret = create_item_payment_intent(item)
    except (PaymentServiceError, stripe.StripeError, ValueError) as exc:
        return _error_response(exc)
    return JsonResponse({"client_secret": client_secret})


@require_GET
def success_page(request):
    return render(request, "payments/success.html")


@require_GET
def cancel_page(request):
    return render(request, "payments/cancel.html")
