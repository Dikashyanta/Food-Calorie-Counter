"""
Root URL configuration for the Foodie Calorie Counter project.

Routes:
  /        -> counter app (home view)
  /admin/  -> Django admin
"""
from django.contrib import admin
from django.urls import path, include

# ── Admin site branding ──────────────────────────────────────────────────────
admin.site.site_header = 'Foodie Admin'
admin.site.site_title = 'Foodie Calorie Counter'
admin.site.index_title = 'Dashboard'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('counter.urls', namespace='counter')),
]
