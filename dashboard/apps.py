# dashboard/apps.py

from django.apps import AppConfig

class DashboardConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dashboard'
    
    # Este é o nome que vai aparecer no painel de administração do Django (admin)
    verbose_name = 'Sistema Fuzzy de Burnout'