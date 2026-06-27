"""
Basic tests for the counter app.

Run with:  python manage.py test counter
"""

from django.test import TestCase
from django.urls import reverse

from .views import _compute_burn_times


class ComputeBurnTimesTests(TestCase):
    """Tests for the _compute_burn_times helper."""

    def test_returns_empty_dict_for_zero_calories(self):
        self.assertEqual(_compute_burn_times(0), {})

    def test_returns_empty_dict_for_none(self):
        self.assertEqual(_compute_burn_times(None), {})

    def test_jogging_minutes_for_600_kcal(self):
        result = _compute_burn_times(600)
        # 600 kcal / 10 kcal per min = 60 min
        self.assertEqual(result['jogging'], 60)

    def test_all_activities_present(self):
        result = _compute_burn_times(300)
        expected_keys = {'jogging', 'power_yoga', 'weightlifting', 'brisk_walking'}
        self.assertEqual(set(result.keys()), expected_keys)

    def test_minimum_one_minute(self):
        # Even a tiny calorie count should return at least 1 minute
        result = _compute_burn_times(1)
        for minutes in result.values():
            self.assertGreaterEqual(minutes, 1)


class HomeViewTests(TestCase):
    """Smoke tests for the home view."""

    def test_get_returns_200(self):
        response = self.client.get(reverse('counter:home'))
        self.assertEqual(response.status_code, 200)

    def test_get_has_no_result(self):
        response = self.client.get(reverse('counter:home'))
        self.assertIsNone(response.context['result'])

    def test_post_empty_query_returns_error(self):
        response = self.client.post(reverse('counter:home'), {'query': ''})
        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(response.context['error'])

    def test_post_nepali_food_returns_result(self):
        response = self.client.post(reverse('counter:home'), {'query': 'momo'})
        self.assertEqual(response.status_code, 200)
        result = response.context['result']
        self.assertIsNotNone(result)
        self.assertIn('Momo', result['name'])

    def test_post_nepali_food_returns_burn_times(self):
        response = self.client.post(reverse('counter:home'), {'query': 'dal bhat'})
        burn_times = response.context['burn_times']
        self.assertIn('jogging', burn_times)
        self.assertGreater(burn_times['jogging'], 0)
