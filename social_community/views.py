from django.shortcuts import render

def community_home(request):
    """Page principale du module Communaute"""
    context = {'page_title': 'Communaute'}
    return render(request, 'social_community/home.html', context)
