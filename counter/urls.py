"""
URL configuration for the counter app.

All routes defined here are mounted under the project root by foodie/urls.py.
"""

from django.urls import path
from . import views

app_name = 'counter'

urlpatterns = [
    path('', views.home, name='home'),
]
