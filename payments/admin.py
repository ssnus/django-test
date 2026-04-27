from django.contrib import admin
from .models import Discount, Item, Order, Tax


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "price", "currency")
    list_filter = ("currency",)
    search_fields = ("name",)


@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "percent_off", "active", "stripe_coupon_id")
    list_filter = ("active",)
    search_fields = ("name", "stripe_coupon_id")


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "percentage", "inclusive", "active", "stripe_tax_rate_id")
    list_filter = ("active", "inclusive")
    search_fields = ("name", "stripe_tax_rate_id")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "currency", "total_price", "discount", "tax", "created_at")
    list_filter = ("created_at",)
    filter_horizontal = ("items",)
