from django.urls import path
from . import views

app_name = "payment"

urlpatterns = [
    path("<str:order_id>/", views.select_method, name="select"),
    path("success/<str:order_id>/", views.success, name="success"),
]

