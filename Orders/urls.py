from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("", views.index, name="index"),
    path("checkout/", views.place, name="place"),
    path("<str:order_id>/", views.detail, name="detail"),
]
