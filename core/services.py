from django.db import transaction
from django.utils import timezone
from .models import PromoCode, Certificate


def redeem_promo(input_promo_code):
    """
    Главная функция выдачи сертификата.
    Принимает промокод, нормализует его (делает капсом) и выдает сертификат.
    Возвращает: (Успех/Неуспех, Текст сообщения или Код сертификата)
    """

    # 1. Очищаем ввод от пробелов и переводим в ВЕРХНИЙ РЕГИСТР
    clean_code = input_promo_code.strip().upper()

    # 2. Ищем промокод
    try:
        promo = PromoCode.objects.get(code=clean_code)
    except PromoCode.DoesNotExist:
        return False, "Ошибка: Такой промокод не найден."

    # 3. Если сертификат уже выдан этому человеку — показываем его снова
    if promo.certificate:
        return True, promo.certificate.code

    # 4. Пытаемся выдать новый (Атомарная транзакция)
    try:
        with transaction.atomic():
            # Блокируем строку на долю секунды, чтобы никто не перехватил
            free_cert = Certificate.objects.select_for_update().filter(is_taken=False).first()

            if not free_cert:
                return False, "Сертификаты закончились. Обратитесь к администратору."

            # Помечаем сертификат как занятый
            free_cert.is_taken = True
            free_cert.save()

            # Привязываем к промокоду
            promo.certificate = free_cert
            promo.activated_at = timezone.now()
            promo.save()

            return True, free_cert.code

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        return False, "Произошла техническая ошибка. Попробуйте позже."