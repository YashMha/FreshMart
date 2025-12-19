from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Q
from Products.models import Category, Product
from .models import Cart, CartItem
from django.http import JsonResponse


def _get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.save()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart


def index(request):
    cart = _get_or_create_cart(request)
    categories = Category.objects.all().order_by("name")
    context = {
        "cart": cart,
        "items": cart.items.select_related("product", "product__category"),
        "categories": categories,
        "active_category_slug": None,
        "q": request.GET.get("q", ""),
    }
    return render(request, "cart/cart.html", context)


@require_POST
def add(request, product_id):
    cart = _get_or_create_cart(request)
    product = get_object_or_404(Product, pk=product_id, is_available=True)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": 1})
    if not created:
        new_qty = item.quantity + 1
        if new_qty > product.stock_quantity:
            messages.error(request, "Cannot add more than available stock.")
        else:
            item.quantity = new_qty
            item.save(update_fields=["quantity"])
            messages.success(request, "Updated quantity in cart.")
    else:
        messages.success(request, "Added to cart.")
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        count = cart.total_items
        return JsonResponse({"ok": True, "cart_count": count})
    return redirect(request.META.get("HTTP_REFERER", "cart:index"))


@require_POST
def update(request, item_id):
    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    try:
        qty = int(request.POST.get("quantity", item.quantity))
    except ValueError:
        qty = item.quantity
    if qty < 1:
        qty = 1
    if qty > item.product.stock_quantity:
        messages.error(request, "Quantity exceeds available stock.")
    else:
        item.quantity = qty
        item.save(update_fields=["quantity"])
        messages.success(request, "Cart updated.")
    return redirect("cart:index")


@require_POST
def remove(request, item_id):
    cart = _get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    item.delete()
    messages.success(request, "Item removed.")
    return redirect("cart:index")
