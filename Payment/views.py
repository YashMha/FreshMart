from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import uuid
from Orders.models import Order
from .models import Payment


@login_required
def select_method(request, order_id):
    order = get_object_or_404(Order, user=request.user, order_id=order_id)
    if hasattr(order, "payment"):
        return redirect("payment:success", order_id=order.order_id)
    if request.method == "POST":
        method = request.POST.get("payment_method")
        if method not in ["COD", "ONLINE"]:
            messages.error(request, "Invalid payment method selected.")
            return redirect("payment:select", order_id=order.order_id)
        status = "PENDING"
        transaction_id = None
        if method == "ONLINE":
            status = "SUCCESS"
            transaction_id = f"TXN-{uuid.uuid4().hex[:10].upper()}"
        payment = Payment.objects.create(
            order=order,
            payment_method=method,
            payment_status=status,
            transaction_id=transaction_id,
            payment_date=timezone.now(),
        )
        if method == "COD" or payment.payment_status == "SUCCESS":
            order.status = "CONFIRMED"
            order.save(update_fields=["status"])
        messages.success(request, "Payment recorded successfully.")
        return redirect("payment:success", order_id=order.order_id)
    return render(request, "payment/select_method.html", {"order": order})


@login_required
def success(request, order_id):
    order = get_object_or_404(Order, user=request.user, order_id=order_id)
    payment = getattr(order, "payment", None)
    return render(request, "payment/success.html", {"order": order, "payment": payment})
