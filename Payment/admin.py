from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "payment_method", "payment_status", "transaction_id", "payment_date")
    list_filter = ("payment_method", "payment_status", "payment_date")
    search_fields = ("order__order_id", "transaction_id")

