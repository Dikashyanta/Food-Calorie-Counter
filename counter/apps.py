from django.apps import AppConfig


class CounterConfig(AppConfig):
    """App configuration for the food calorie counter."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'counter'
    verbose_name = 'Food Calorie Counter'
