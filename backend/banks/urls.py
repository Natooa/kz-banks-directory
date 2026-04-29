from django.urls import path
from .views import BankListView, BankDetailView, parse_banks_view

urlpatterns = [
    path("banks/", BankListView.as_view(), name="bank-list"),
    path("banks/parse/", parse_banks_view, name="bank-parse"),
    path("banks/<int:pk>/", BankDetailView.as_view(), name="bank-detail"),
]