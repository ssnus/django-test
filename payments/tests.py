from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse

from payments.models import CurrencyChoices, Discount, Item, Order, Tax


class ModelTests(TestCase):
    def test_order_total_price(self):
        item_a = Item.objects.create(name="A", description="A", price=1000, currency=CurrencyChoices.USD)
        item_b = Item.objects.create(name="B", description="B", price=500, currency=CurrencyChoices.USD)
        order = Order.objects.create()
        order.items.set([item_a, item_b])
        self.assertEqual(order.total_price, 1500)


class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.item = Item.objects.create(
            name="Test item",
            description="Test description",
            price=2500,
            currency=CurrencyChoices.USD,
        )

    @patch("payments.views.create_item_checkout_session")
    def test_buy_item_returns_session_id(self, mock_create_session):
        mock_create_session.return_value = "cs_test_123"
        response = self.client.get(reverse("buy-item", args=[self.item.id]))
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"id": "cs_test_123"})

    def test_item_page_renders(self):
        response = self.client.get(reverse("item-detail", args=[self.item.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.item.name)

    @patch("payments.views.create_item_payment_intent")
    def test_payment_intent_returns_client_secret(self, mock_intent):
        mock_intent.return_value = "pi_test_secret"
        response = self.client.get(reverse("payment-intent", args=[self.item.id]))
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"client_secret": "pi_test_secret"})

    def test_root_redirects_to_item_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, f"/item/{self.item.id}")


class ServiceTests(TestCase):
    @patch("payments.services.checkout.get_stripe_client")
    def test_create_order_checkout_session(self, mock_client_factory):
        item = Item.objects.create(name="A", description="Desc", price=1000, currency=CurrencyChoices.USD)
        discount = Discount.objects.create(name="Sale", percent_off=10)
        tax = Tax.objects.create(name="VAT", percentage=20, inclusive=False)
        order = Order.objects.create(discount=discount, tax=tax)
        order.items.add(item)

        mock_client = mock_client_factory.return_value
        mock_client.tax_rates.create.return_value.id = "txr_test"
        mock_client.coupons.create.return_value.id = "cpn_test"
        mock_client.checkout.sessions.create.return_value.id = "cs_order_123"

        from payments.services.checkout import create_order_checkout_session

        session_id = create_order_checkout_session(
            order,
            success_url="https://example.com/success",
            cancel_url="https://example.com/cancel",
        )
        self.assertEqual(session_id, "cs_order_123")
        mock_client.coupons.create.assert_called_once()
        mock_client.checkout.sessions.create.assert_called_once()
        discounts = mock_client.checkout.sessions.create.call_args.kwargs["params"]["discounts"]
        self.assertEqual(discounts, [{"coupon": mock_client.coupons.create.return_value.id}])
