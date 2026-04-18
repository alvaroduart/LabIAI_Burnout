# core_project/urls.py

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Esta linha direciona a raiz do site ('') para as rotas do ficheiro dashboard/urls.py
    path('', include('dashboard.urls')), 
]