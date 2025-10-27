from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from user_management.models import UserProfile


def admin_required(view_func):
    """Decorateur pour verifier si l'utilisateur est administrateur"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Vous devez etre connecte.')
            return redirect('user_management:login')
        
        if not hasattr(request.user, 'profile') or not request.user.profile.is_admin:
            messages.error(request, 'Acces refuse. Vous devez etre administrateur.')
            return redirect('home')
        
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def dashboard_home(request):
    """Page principale du module Dashboard Admin"""
    # Statistiques
    total_users = User.objects.count()
    admin_users = UserProfile.objects.filter(role='admin').count()
    regular_users = UserProfile.objects.filter(role='user').count()
    recent_users = User.objects.order_by('-date_joined')[:5]
    
    context = {
        'page_title': 'Dashboard Administrateur',
        'total_users': total_users,
        'admin_users': admin_users,
        'regular_users': regular_users,
        'recent_users': recent_users,
    }
    return render(request, 'admin_dashboard/home.html', context)


@admin_required
def user_list(request):
    """Liste de tous les utilisateurs"""
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    
    users = User.objects.select_related('profile').all()
    
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    if role_filter:
        users = users.filter(profile__role=role_filter)
    
    users = users.order_by('-date_joined')
    
    context = {
        'page_title': 'Gestion des Utilisateurs',
        'users': users,
        'search_query': search_query,
        'role_filter': role_filter,
    }
    return render(request, 'admin_dashboard/user_list.html', context)


@admin_required
def user_detail(request, user_id):
    """Details d'un utilisateur"""
    user = get_object_or_404(User, id=user_id)
    
    context = {
        'page_title': f'Utilisateur: {user.username}',
        'profile_user': user,
    }
    return render(request, 'admin_dashboard/user_detail.html', context)


@admin_required
def user_edit(request, user_id):
    """Modification d'un utilisateur par l'admin"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        # Mise a jour des informations de base
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.is_active = request.POST.get('is_active') == 'on'
        user.save()
        
        # Mise a jour du role
        role = request.POST.get('role', 'user')
        user.profile.role = role
        user.profile.save()
        
        messages.success(request, f'Utilisateur {user.username} mis a jour avec succes!')
        return redirect('admin_dashboard:user_detail', user_id=user.id)
    
    context = {
        'page_title': f'Modifier: {user.username}',
        'profile_user': user,
    }
    return render(request, 'admin_dashboard/user_edit.html', context)


@admin_required
def user_delete(request, user_id):
    """Suppression d'un utilisateur"""
    user = get_object_or_404(User, id=user_id)
    
    # Empecher la suppression de son propre compte
    if user == request.user:
        messages.error(request, 'Vous ne pouvez pas supprimer votre propre compte!')
        return redirect('admin_dashboard:user_list')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'Utilisateur {username} supprime avec succes!')
        return redirect('admin_dashboard:user_list')
    
    context = {
        'page_title': f'Supprimer: {user.username}',
        'profile_user': user,
    }
    return render(request, 'admin_dashboard/user_delete.html', context)


@admin_required
def toggle_user_status(request, user_id):
    """Activer/Desactiver un utilisateur"""
    user = get_object_or_404(User, id=user_id)
    
    if user == request.user:
        messages.error(request, 'Vous ne pouvez pas modifier votre propre statut!')
        return redirect('admin_dashboard:user_list')
    
    user.is_active = not user.is_active
    user.save()
    
    status = 'active' if user.is_active else 'desactive'
    messages.success(request, f'Utilisateur {user.username} {status} avec succes!')
    
    return redirect('admin_dashboard:user_list')
