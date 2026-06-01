from django.shortcuts import render
import json
from urllib.parse import quote_plus
from urllib.request import Request, urlopen

# Create your views here.
def home(request):
    context = {
        'query': 'Enter a food item above...',
        'result': None,
        'error': None,
    }

    if request.method == 'POST':
        query = request.POST.get('query', '').strip()
        context['query'] = query

        if not query:
            context['error'] = 'Please enter a food name.'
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

                context['result'] = {
                    'name': product.get('product_name', query).title(),
                    'calories': calories,
                    'carbs': nutriments.get('carbohydrates_100g'),
                    'protein': nutriments.get('proteins_100g'),
                    'fat': nutriments.get('fat_100g'),
                    'saturated_fat': nutriments.get('saturated-fat_100g'),
                    'fiber': nutriments.get('fiber_100g'),
                    'sodium': nutriments.get('sodium_100g'),
                    'sugar': nutriments.get('sugars_100g'),
                }
        except Exception as e:
            context['error'] = 'Unable to fetch nutrition data at this time.'
            print(e)

    return render(request, 'counter/home.html', context)

    