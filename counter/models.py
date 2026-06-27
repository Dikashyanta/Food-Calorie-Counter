from django.db import models


class FoodSearchLog(models.Model):
    """Records each food search made by a user."""

    search_query = models.CharField(
        max_length=255,
        help_text='The food name that was searched.',
    )
    calories_found = models.FloatField(
        null=True,
        blank=True,
        help_text='Calories returned for this search (kcal per 100 g).',
    )
    searched_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp of when the search was performed.',
    )

    class Meta:
        ordering = ['-searched_at']
        verbose_name = 'Food Search Log'
        verbose_name_plural = 'Food Search Logs'

    def __str__(self):
        cal = f'{self.calories_found} kcal' if self.calories_found is not None else 'N/A'
        return f'{self.search_query} — {cal} ({self.searched_at:%Y-%m-%d %H:%M})'
