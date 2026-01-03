from django.db import models


# ====================================================================
# 1. МОДЕЛЬ ПРОМОКОДОВ (Список кодов, которые можно активировать)
# ====================================================================

class PromoCode(models.Model):
    # Уникальный код (ключ)
    code = models.CharField(max_length=20, unique=True, verbose_name="Промокод")
    # Был ли код использован? (Изначально False)
    is_used = models.BooleanField(default=False, verbose_name="Использован")
    # Дата добавления
    date_added = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")

    def __str__(self):
        return self.code

    class Meta:
        verbose_name = "Промокод"
        verbose_name_plural = "Промокоды"
        ordering = ['-date_added']


# ====================================================================
# 2. МОДЕЛЬ СЕРТИФИКАТОВ (Выданные сертификаты)
# ====================================================================

class Certificate(models.Model):
    # Код сертификата (генерируется при активации)
    cert_code = models.CharField(max_length=25, unique=True, verbose_name="Код сертификата")
    # Ссылка на использованный промокод
    promo_code = models.OneToOneField(PromoCode, on_delete=models.SET_NULL, null=True, verbose_name="Промокод")
    # Был ли сертификат выдан (Всегда True, т.к. создается при выдаче)
    is_issued = models.BooleanField(default=True, verbose_name="Выдан клиенту")
    # Дата выдачи
    date_added = models.DateTimeField(auto_now_add=True, verbose_name="Дата выдачи")

    def __str__(self):
        return self.cert_code

    class Meta:
        verbose_name = "Сертификат"
        verbose_name_plural = "Сертификаты"
        ordering = ['-date_added']