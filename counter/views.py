"""
views.py — Food Calorie Counter

Handles food nutrition lookup from a local Nepali food database and the
Open Food Facts API. Also computes estimated exercise durations needed
to burn the retrieved calories.
"""

from django.shortcuts import render
import json
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

# ---------------------------------------------------------------------------
# Calories burned per minute for common activities (approximate averages)
# ---------------------------------------------------------------------------
CALORIE_BURN_RATES = {
    'jogging': 10,        # ~10 kcal/min at moderate pace
    'power_yoga': 7,      # ~7  kcal/min
    'weightlifting': 6,   # ~6  kcal/min
    'brisk_walking': 5,   # ~5  kcal/min
}
LOCAL_NEPALI_FOODS = {
    'dal bhat': {
        'name': 'Dal Bhat',
        'calories': 600,
        'carbs': 95,
        'protein': 18,
        'fat': 18,
        'saturated_fat': 4,
        'fiber': 8,
        'sodium': 1200,
        'sugar': 4,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/6/64/Nepali_food_Dalbhat.jpg',
    },
    'momo': {
        'name': 'Momos',
        'calories': 280,
        'carbs': 35,
        'protein': 10,
        'fat': 10,
        'saturated_fat': 3,
        'fiber': 2,
        'sodium': 650,
        'sugar': 2,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/0/0f/Chicken_momos.JPG',
    },
    'veg momo': {
        'name': 'Veg Momos',
        'calories': 250,
        'carbs': 40,
        'protein': 8,
        'fat': 8,
        'saturated_fat': 2,
        'fiber': 4,
        'sodium': 600,
        'sugar': 3,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/4/42/Veg_Momos.jpg',
    },
    'pork momo': {
        'name': 'Pork Momos',
        'calories': 320,
        'carbs': 36,
        'protein': 14,
        'fat': 14,
        'saturated_fat': 4,
        'fiber': 2,
        'sodium': 700,
        'sugar': 2,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/f/f5/Pork_momos.JPG',
    },
    'buff momo': {
        'name': 'Buff Momos',
        'calories': 330,
        'carbs': 35,
        'protein': 16,
        'fat': 15,
        'saturated_fat': 5,
        'fiber': 2,
        'sodium': 720,
        'sugar': 2,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/0/0f/Chicken_momos.JPG',
    },
    'chicken momo': {
        'name': 'Chicken Momos',
        'calories': 300,
        'carbs': 34,
        'protein': 14,
        'fat': 12,
        'saturated_fat': 3,
        'fiber': 2,
        'sodium': 680,
        'sugar': 2,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/0/0f/Chicken_momos.JPG',
    },
    'mutton momo': {
        'name': 'Mutton Momos',
        'calories': 340,
        'carbs': 33,
        'protein': 17,
        'fat': 16,
        'saturated_fat': 5,
        'fiber': 2,
        'sodium': 730,
        'sugar': 2,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/8/8a/Mutton_momos.jpg',
    },
    'sekawa': {
        'name': 'Sekawa',
        'calories': 190,
        'carbs': 6,
        'protein': 20,
        'fat': 10,
        'saturated_fat': 4,
        'fiber': 0,
        'sodium': 800,
        'sugar': 0,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/8/8c/Sekuwa.jpg',
    },
    'pork sekawa': {
        'name': 'Pork Sekawa',
        'calories': 220,
        'carbs': 6,
        'protein': 18,
        'fat': 14,
        'saturated_fat': 5,
        'fiber': 0,
        'sodium': 850,
        'sugar': 0,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/8/8c/Sekuwa.jpg',
    },
    'buff sekawa': {
        'name': 'Buff Sekawa',
        'calories': 230,
        'carbs': 6,
        'protein': 19,
        'fat': 15,
        'saturated_fat': 6,
        'fiber': 0,
        'sodium': 860,
        'sugar': 0,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/8/8c/Sekuwa.jpg',
    },
    'chicken sekawa': {
        'name': 'Chicken Sekawa',
        'calories': 210,
        'carbs': 6,
        'protein': 18,
        'fat': 13,
        'saturated_fat': 4,
        'fiber': 0,
        'sodium': 820,
        'sugar': 0,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/8/8c/Sekuwa.jpg',
    },
    'mutton sekawa': {
        'name': 'Mutton Sekawa',
        'calories': 240,
        'carbs': 6,
        'protein': 20,
        'fat': 16,
        'saturated_fat': 6,
        'fiber': 0,
        'sodium': 870,
        'sugar': 0,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/8/8c/Sekuwa.jpg',
    },
    'chatpatey': {
        'name': 'Chatpatey',
        'calories': 210,
        'carbs': 34,
        'protein': 4,
        'fat': 8,
        'saturated_fat': 2,
        'fiber': 4,
        'sodium': 450,
        'sugar': 12,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/4/4f/Chatpatey.jpg',
    },
    'panipuri': {
        'name': 'Panipuri',
        'calories': 180,
        'carbs': 25,
        'protein': 4,
        'fat': 6,
        'saturated_fat': 1.5,
        'fiber': 2,
        'sodium': 600,
        'sugar': 6,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/1/11/Pani_Puri.jpg',
    },
    'pani puri': {
        'name': 'Pani Puri',
        'calories': 180,
        'carbs': 25,
        'protein': 4,
        'fat': 6,
        'saturated_fat': 1.5,
        'fiber': 2,
        'sodium': 600,
        'sugar': 6,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/1/11/Pani_Puri.jpg',
    },
    'chatpattey': {
        'name': 'Chatpatey',
        'calories': 210,
        'carbs': 34,
        'protein': 4,
        'fat': 8,
        'saturated_fat': 2,
        'fiber': 4,
        'sodium': 450,
        'sugar': 12,
        'image': 'https://upload.wikimedia.org/wikipedia/commons/4/4f/Chatpatey.jpg',
    },
}

def _compute_burn_times(calories):
    """Return a dict of activity -> minutes needed to burn `calories`."""
    if not calories:
        return {}
    return {
        activity: max(1, round(calories / rate))
        for activity, rate in CALORIE_BURN_RATES.items()
    }


def home(request):
    """Render the home page and handle food nutrition lookups."""
    context = {
        'query': '',
        'result': None,
        'error': None,
        'burn_times': {},
    }

    if request.method == 'POST':
        query = request.POST.get('query', '').strip()
        context['query'] = query

        if not query:
            context['error'] = 'Please enter a food name.'
            return render(request, 'counter/home.html', context)

        search_key = query.lower()
        local_food = LOCAL_NEPALI_FOODS.get(search_key)
        if not local_food:
            for key, food in LOCAL_NEPALI_FOODS.items():
                if key in search_key:
                    local_food = food
                    break

        if local_food:
            context['result'] = local_food
            context['burn_times'] = _compute_burn_times(local_food.get('calories'))
            return render(request, 'counter/home.html', context)

        search_url = (
            'https://world.openfoodfacts.org/cgi/search.pl?search_terms={}&search_simple=1'
            '&action=process&json=1&page_size=1'
        ).format(quote_plus(query))

        req = Request(search_url, headers={'User-Agent': 'Food Calorie Counter'})
        try:
            with urlopen(req) as response:
                content = response.read()
            data = json.loads(content)
            products = data.get('products', [])

            if not products:
                context['error'] = 'No matching food item found. Try another search.'
            else:
                product = products[0]
                nutriments = product.get('nutriments', {})
                calories = nutriments.get('energy-kcal_100g') or nutriments.get('energy-kcal')
                if calories is None:
                    calories = nutriments.get('energy_100g')

                result = {
                    'name': product.get('product_name', query).title(),
                    'calories': calories,
                    'carbs': nutriments.get('carbohydrates_100g'),
                    'protein': nutriments.get('proteins_100g'),
                    'fat': nutriments.get('fat_100g'),
                    'saturated_fat': nutriments.get('saturated-fat_100g'),
                    'fiber': nutriments.get('fiber_100g'),
                    'sodium': nutriments.get('sodium_100g'),
                    'sugar': nutriments.get('sugars_100g'),
                    'image': product.get('image_front_small_url') or product.get('image_url'),
                }
                context['result'] = result
                context['burn_times'] = _compute_burn_times(calories)
        except Exception as e:
            context['error'] = 'Unable to fetch nutrition data at this time. Please try again.'
            print(f'[Food Calorie Counter] API error: {e}')

    return render(request, 'counter/home.html', context)