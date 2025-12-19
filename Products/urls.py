from django.urls import path
from .views import (
    ProductListView,
    ProductDetailView,
    CategoryProductListView,
    search_suggestions,
    add_review,
)

app_name = "products"

urlpatterns = [
    path("", ProductListView.as_view(), name="product_list"),
    path("<int:pk>/", ProductDetailView.as_view(), name="product_detail"),
    path("category/<slug:slug>/", CategoryProductListView.as_view(), name="category_products"),
    path("search/suggestions/", search_suggestions, name="search_suggestions"),
    path("<int:pk>/review/", add_review, name="add_review"),
]
