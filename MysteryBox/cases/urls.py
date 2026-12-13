from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("cases/create/", views.case_create, name="case_create"),
    path("cases/<slug:slug>/", views.case_detail, name="case_detail"),
    path("my-cases/", views.my_cases, name="my_cases"),
]
