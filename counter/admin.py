from django.contrib import admin

from .models import FoodSearchLog


@admin.register(FoodSearchLog)
class FoodSearchLogAdmin(admin.ModelAdmin):
    """Admin view for food search logs."""

    list_display = ('search_query', 'calories_found', 'searched_at')
    list_filter = ('searched_at',)
    search_fields = ('search_query',)
    readonly_fields = ('searched_at',)
    ordering = ('-searched_at',)
