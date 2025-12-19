from django.db.models import Q
from django.views.generic import ListView, DetailView, TemplateView
from .models import Product, Category
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.urls import reverse
from django.db.models import Sum
from Orders.models import OrderItem
from django.utils.decorators import method_decorator


class ProductListView(ListView):
    model = Product
    template_name = "products/product_list.html"
    context_object_name = "products"

    def get_queryset(self):
        qs = super().get_queryset().select_related("category")
        query = self.request.GET.get("q")
        if query:
            qs = qs.filter(Q(name__icontains=query) | Q(description__icontains=query))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.all().order_by("name")
        ctx["q"] = self.request.GET.get("q", "")
        ctx["active_category_slug"] = None
        return ctx


class ProductDetailView(DetailView):
    model = Product
    template_name = "products/product_detail.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        product = ctx["product"]
        from .models import Review
        reviews = Review.objects.filter(product=product).select_related("user").order_by("-created_at")
        avg = reviews.aggregate(avg=Sum("rating"))["avg"] or 0
        count = reviews.count()
        avg_rating = (avg / count) if count else 0
        related = Product.objects.filter(category=product.category, is_available=True).exclude(pk=product.pk).order_by("-created_at")[:8]
        popular_ids = list(OrderItem.objects.values("product").annotate(total=Sum("quantity")).order_by("-total").values_list("product", flat=True)[:8])
        popular = Product.objects.filter(pk__in=popular_ids, is_available=True)
        featured = Product.objects.filter(is_available=True).order_by("-created_at")[:8]
        ctx.update({
            "reviews": reviews,
            "avg_rating": round(avg_rating, 1),
            "related_products": related,
            "popular_products": popular,
            "featured_products": featured,
        })
        return ctx


class CategoryProductListView(ListView):
    model = Product
    template_name = "products/category_products.html"
    context_object_name = "products"

    def get_queryset(self):
        slug = self.kwargs.get("slug")
        query = self.request.GET.get("q")
        qs = Product.objects.filter(category__slug=slug, is_available=True).select_related("category")
        if query:
            qs = qs.filter(Q(name__icontains=query) | Q(description__icontains=query))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        slug = self.kwargs.get("slug")
        category = Category.objects.filter(slug=slug).first()
        ctx["category"] = category
        ctx["categories"] = Category.objects.all().order_by("name")
        ctx["q"] = self.request.GET.get("q", "")
        ctx["active_category_slug"] = slug
        return ctx


class HomeView(TemplateView):
    template_name = "products/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.all().order_by("name")
        ctx["featured_products"] = Product.objects.filter(is_available=True).order_by("-created_at")[:8]
        return ctx


def search_suggestions(request):
    q = request.GET.get("q", "").strip()
    if not q:
        return JsonResponse({"results": []})
    qs = Product.objects.filter(is_available=True).filter(Q(name__icontains=q) | Q(description__icontains=q)).select_related("category")[:8]
    results = []
    for p in qs:
        results.append({
            "id": p.id,
            "name": p.name,
            "price": str(p.price),
            "category": p.category.name,
            "image": (p.product_image.url if p.product_image else ""),
            "url": reverse("products:product_detail", args=[p.id]),
        })
    return JsonResponse({"results": results})


@login_required
def add_review(request, pk):
    from .models import Review
    product = Product.objects.filter(pk=pk, is_available=True).first()
    if not product:
        return redirect("products:product_list")
    if request.method == "POST":
        try:
            rating = int(request.POST.get("rating", 5))
        except ValueError:
            rating = 5
        if rating < 1:
            rating = 1
        if rating > 5:
            rating = 5
        comment = request.POST.get("comment", "").strip()
        Review.objects.create(user=request.user, product=product, rating=rating, comment=comment)
        return redirect("products:product_detail", pk=product.id)
    return redirect("products:product_detail", pk=product.id)
