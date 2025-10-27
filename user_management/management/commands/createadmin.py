from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from user_management.models import UserProfile


class Command(BaseCommand):
    help = 'Cree un administrateur avec le role admin'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, help='Nom d\'utilisateur')
        parser.add_argument('--email', type=str, help='Email')
        parser.add_argument('--password', type=str, help='Mot de passe')

    def handle(self, *args, **options):
        username = options.get('username')
        email = options.get('email')
        password = options.get('password')

        # Si pas d'arguments, mode interactif
        if not username:
            username = input('Nom d\'utilisateur: ')
        if not email:
            email = input('Email: ')
        if not password:
            from getpass import getpass
            password = getpass('Mot de passe: ')
            password_confirm = getpass('Confirmer le mot de passe: ')
            if password != password_confirm:
                self.stdout.write(self.style.ERROR('Les mots de passe ne correspondent pas!'))
                return

        # Verifier si l'utilisateur existe deja
        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f'L\'utilisateur {username} existe deja!'))
            return

        # Creer le superuser
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )

        # Le profil est cree automatiquement par le signal avec role='admin'
        # Mais on s'assure qu'il a bien le role admin
        user.profile.role = 'admin'
        user.profile.save()

        self.stdout.write(self.style.SUCCESS(f'Administrateur {username} cree avec succes!'))
        self.stdout.write(self.style.SUCCESS(f'Role: {user.profile.get_role_display()}'))
