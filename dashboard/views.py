from django.shortcuts import render
from .analytics.visualizations import get_visualizations

def index(request):
    selected_city = request.GET.get('city')
    plots, metrics, cities = get_visualizations(selected_city)
    context = {
        'plots': plots,
        'metrics': metrics,
        'cities': cities,
        'selected_city': selected_city
    }
    return render(request, 'dashboard/index.html', context)
