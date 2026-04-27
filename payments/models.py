from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Sum


class CurrencyChoices(models.TextChoices):
    USD = "usd", "USD"
    EUR = "eur", "EUR"


class Item(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.PositiveIntegerField(help_text="Price in the smallest currency unit.")
    currency = models.CharField(max_length=3, choices=CurrencyChoices.choices, default=CurrencyChoices.USD)

    def __str__(self) -> str:
        return f"{self.name} ({self.currency.upper()})"


class Discount(models.Model):
    name = models.CharField(max_length=255)
    percent_off = models.DecimalField(max_digits=5, decimal_places=2)
    stripe_coupon_id = models.CharField(max_length=255, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        super().clean()
        if self.percent_off <= 0 or self.percent_off > 100:
            raise ValidationError("percent_off must be between 0 and 100.")


class Tax(models.Model):
    name = models.CharField(max_length=255)
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    stripe_tax_rate_id = models.CharField(max_length=255, blank=True)
    inclusive = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        super().clean()
        if self.percentage < 0 or self.percentage > 100:
            raise ValidationError("percentage must be between 0 and 100.")


class Order(models.Model):
    items = models.ManyToManyField(Item, related_name="orders")
    discount = models.ForeignKey(Discount, null=True, blank=True, on_delete=models.SET_NULL)
    tax = models.ForeignKey(Tax, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Order #{self.pk}"

    @property
    def currency(self) -> str | None:
        first_item = self.items.first()
        return first_item.currency if first_item else None

    @property
    def total_price(self) -> int:
        return self.items.aggregate(total=Sum("price")).get("total") or 0

    def clean(self) -> None:
        super().clean()
        currencies = set(self.items.values_list("currency", flat=True))
        if len(currencies) > 1:
            raise ValidationError("All items in an order must have the same currency.")
