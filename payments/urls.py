from django.urls import path

from payments import views

urlpatterns = [
    path("", views.checkout_redirect, name="checkout-redirect"),
    path("item/<int:item_id>", views.item_detail, name="item-detail"),
    path("buy/<int:item_id>", views.buy_item, name="buy-item"),
    path("buy-order/<int:order_id>", views.buy_order, name="buy-order"),
    path("intent/<int:item_id>", views.create_payment_intent, name="payment-intent"),
    path("success", views.success_page, name="success-page"),
    path("cancel", views.cancel_page, name="cancel-page"),
]
