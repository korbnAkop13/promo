from django.contrib import admin
from django.urls import path, reverse  # <--- ДОБАВЛЕНО: reverse
from django.shortcuts import redirect
from django.db import IntegrityError
from django.contrib import messages


from .models import PromoCode, Certificate
from .views import import_promo_codes  # Импортируем нашу функцию


# ====================================================================
# 1. МОДЕЛЬ ПРОМОКОДОВ (PromoCode)
# ====================================================================

@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    # Поля, которые показываем в списке
    list_display = ('code', 'is_used', 'date_added')
    # Фильтр по статусу
    list_filter = ('is_used', 'date_added')
    # Поиск по коду
    search_fields = ('code',)

    # Поля, доступные только для чтения (запрещаем менять статус)
    readonly_fields = ('is_used', 'date_added')

    # ----------------------------------------------------
    # НОВЫЙ ФУНКЦИОНАЛ: Кнопка "Импорт" в списке
    # ----------------------------------------------------

    def get_urls(self):
        urls = super().get_urls()
        # Добавляем наш путь 'import/' к путям админки. Имя: 'promocode_import'
        my_urls = [
            path('import/', self.admin_site.admin_view(self.import_view), name='promocode_import'),
        ]
        return my_urls + urls

    def import_view(self, request):
        """Перенаправляем запрос в нашу функцию из views.py"""
        return import_promo_codes(request)

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}

        # ИСПРАВЛЕНИЕ ОШИБКИ: Используем стандартную функцию reverse()
        # Имя URL: app_label_model_name_url_name
        # В нашем случае: core_promocode_promocode_import
        url_name = f'admin:{self.opts.app_label}_{self.opts.model_name}_import'  # <--- ИСПРАВЛЕННЫЙ ФОРМАТ

        extra_context['import_url'] = reverse(url_name)  # <--- ИСПРАВЛЕНО

        return super().changelist_view(request, extra_context=extra_context)


# ====================================================================
# 2. МОДЕЛЬ СЕРТИФИКАТОВ (Certificate)
# ====================================================================

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('cert_code', 'promo_code', 'is_issued', 'date_added')
    list_filter = ('is_issued', 'date_added')
    search_fields = ('cert_code', 'promo_code__code')
    # Нельзя редактировать поля после выдачи
    readonly_fields = ('cert_code', 'promo_code', 'is_issued', 'date_added')

    # Убираем кнопку "Добавить" для сертификатов, т.к. они создаются автоматически
    def has_add_permission(self, request):
        return False