from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("accounts/register/", views.register, name="register"),
    path("orders/", views.order_list, name="order-list"),
    path("orders/create/", views.order_create_and_calc, name="order-create"),
    path("orders/<int:pk>/delete/", views.order_delete, name="order-delete"),
]