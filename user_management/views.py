from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, UserUpdateForm
from .models import UserProfile


def user_home(request):
    """Page principale du module Utilisateurs"""
    if request.user.is_authenticated:
        return redirect('user_management:profile', user_id=request.user.id)
    return redirect('user_management:login')


def login_view(request):
    """Page de connexion"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {user.username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    else:
        form = UserLoginForm()
    
    context = {
        'page_title': 'Connexion',
        'form': form
    }
    return render(request, 'user_management/login.html', context)


def logout_view(request):
    """Deconnexion"""
    username = request.user.username
    logout(request)
    messages.success(request, f'Au revoir {username}!')
    return redirect('home')


def register_view(request):
    """Page d'inscription"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Compte cree avec succes pour {username}! Vous pouvez maintenant vous connecter.')
            return redirect('user_management:login')
        else:
            messages.error(request, 'Erreur lors de l\'inscription. Veuillez corriger les erreurs.')
    else:
        form = UserRegistrationForm()
    
    context = {
        'page_title': 'Inscription',
        'form': form
    }
    return render(request, 'user_management/register.html', context)


@login_required
def profile_view(request, user_id):
    """Page de profil utilisateur"""
    user = get_object_or_404(User, id=user_id)
    
    # Seul l'utilisateur lui-meme peut modifier son profil
    is_own_profile = request.user == user
    
    if request.method == 'POST' and is_own_profile:
        user_form = UserUpdateForm(request.POST, instance=user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=user.profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profil mis a jour avec succes!')
            return redirect('user_management:profile', user_id=user.id)
    else:
        user_form = UserUpdateForm(instance=user)
        profile_form = UserProfileForm(instance=user.profile)
    
    context = {
        'page_title': 'Profil',
        'profile_user': user,
        'is_own_profile': is_own_profile,
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'user_management/profile.html', context)
