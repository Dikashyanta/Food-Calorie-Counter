from django.shortcuts import render

# Create your views here.
def home(request):
    return render(request, 'counter/home.html')

# context = {
#     'query': query,
#     'food_name': 'Granola',
#     'calories': 489,
#     'carbs': 66,
#     'protein': 10,
#     'fat': 10,
#     'saturated_fat': 1.7,
#     'fiber': 5.3,
#     'sugar': 24,
#     'sodium': 34,
#     'potassium': 289,
#     'cholesterol': 0,
#     'high_sodium': True,       # boolean — show warning badge or not
#     'jog_mins': 47,
#     'yoga_mins': 81,
#     'weights_mins': 65,
#     'walk_mins': 122,
#     'error': False,
# }