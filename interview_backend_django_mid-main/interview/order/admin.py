from django.contrib import admin

from interview.order.models import Order, OrderTag


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "inventory", "start_date", "embargo_date", "is_active"]
    list_filter = ["is_active", "start_date", "embargo_date"]
    search_fields = ["inventory__name"]


@admin.register(OrderTag)
class OrderTagAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "is_active"]
    search_fields = ["name"]
