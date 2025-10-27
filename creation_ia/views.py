from django.shortcuts import render

def creation_home(request):
    """Page principale du module Création IA"""
    context = {'page_title': 'Création IA'}
    return render(request, 'creation_ia/home.html', context)
