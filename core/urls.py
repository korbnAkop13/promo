from django.urls import path
from . import views

urlpatterns = [
    # Главная страница для клиентов
    path('', views.index, name='index'),

    # Страница импорта для админов
    path('import-promos/', views.import_promo_codes, name='import_promo_codes'),  # <--- ДОБАВИТЬ ЭТО
]