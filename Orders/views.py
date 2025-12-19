from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from decimal import Decimal
import uuid
from Products.models import Category, Product
from Cart.models import Cart, CartItem
from User.models import UserProfile
from .models import Order, OrderItem
from Payment.models import Payment


def _sidebar_ctx(request):
    return {
        "categories": Category.objects.all().order_by("name"),
        "active_category_slug": None,
        "q": request.GET.get("q", ""),
    }


def _get_user_cart(user):
    return Cart.objects.filter(user=user).first()


def _generate_order_id():
    return f"ORD-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"


@login_required
def place(request):
    cart = _get_user_cart(request.user)
    if not cart or cart.items.count() == 0:
        messages.error(request, "Your cart is empty.")
        return redirect("cart:index")
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        full_name = request.POST.get("full_name") or profile.full_name or request.user.username
        phone_number = request.POST.get("phone_number") or profile.phone_number or ""
        delivery_address = request.POST.get("delivery_address") or profile.default_address or ""
        items = list(cart.items.select_related("product"))
        for item in items:
            if item.quantity > item.product.stock_quantity:
                messages.error(request, f"Insufficient stock for {item.product.name}.")
                return redirect("cart:index")
        total = Decimal("0.00")
        for item in items:
            total += item.product.price * item.quantity
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                order_id=_generate_order_id(),
                full_name=full_name,
                phone_number=phone_number,
                delivery_address=delivery_address,
                total=total,
                status="PENDING",
            )
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price,
                )
                item.product.stock_quantity -= item.quantity
                item.product.save(update_fields=["stock_quantity"])
            cart.items.all().delete()
        messages.success(request, "Order placed successfully. Please select payment method.")
        return redirect("payment:select", order_id=order.order_id)
    ctx = {
        "cart": cart,
        "profile": profile,
    }
    ctx.update(_sidebar_ctx(request))
    return render(request, "orders/checkout.html", ctx)


@login_required
def index(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    ctx = {
        "orders": orders,
    }
    ctx.update(_sidebar_ctx(request))
    return render(request, "orders/history.html", ctx)


@login_required
def detail(request, order_id):
    order = get_object_or_404(Order, user=request.user, order_id=order_id)
    ctx = {
        "order": order,
        "items": order.items.select_related("product"),
    }
    ctx.update(_sidebar_ctx(request))
    return render(request, "orders/detail.html", ctx)


