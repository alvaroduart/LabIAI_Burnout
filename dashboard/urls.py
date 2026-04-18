# dashboard/urls.py

from django.urls import path
from . import views

# Declarar o namespace da aplicação (muito útil para projetos com múltiplas apps)
app_name = 'dashboard'

urlpatterns = [
    # A rota vazia '' significa que esta é a página inicial da aplicação.
    # Quando acedida, chama a função 'index' definida no views.py
    path('', views.index, name='index'),
    
    # Endpoint de inferência fuzzy (chama fuzzyf.py diretamente)
    path('api/fuzzy-inference/', views.fuzzy_inference, name='fuzzy_inference'),
]