from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import UserProfile
from Products.models import Category
from Orders.models import Order
from django.views.decorators.http import require_http_methods

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.get_or_create(user=user)
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    ctx = {
        "form": form,
        "categories": Category.objects.all().order_by("name"),
        "active_category_slug": None,
        "q": request.GET.get("q", ""),
    }
    return render(request, "user/register.html", ctx)


@login_required
def profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        profile.full_name = request.POST.get("full_name", profile.full_name)
        profile.phone_number = request.POST.get("phone_number", profile.phone_number)
        profile.default_address = request.POST.get("default_address", profile.default_address)
        profile.save()
        return redirect("user:profile")
    ctx = {
        "profile": profile,
        "recent_orders": Order.objects.filter(user=request.user).order_by("-created_at")[:5],
        "categories": Category.objects.all().order_by("name"),
        "active_category_slug": None,
        "q": request.GET.get("q", ""),
    }
    return render(request, "user/profile.html", ctx)


@require_http_methods(["GET", "POST"])
def logout_view(request):
    logout(request)
    ctx = {
        "categories": Category.objects.all().order_by("name"),
        "active_category_slug": None,
        "q": request.GET.get("q", ""),
    }
    return render(request, "user/logged_out.html", ctx)
