from django import forms
from .models import PromoCode, Certificate

class PromoUploadForm(forms.Form):
    # Поле для ввода Промокода
    code = forms.CharField(
        label="",
        widget=forms.TextInput(attrs={
            'class': 'w-full p-4 text-3xl border-4 border-blue-500 rounded-lg focus:outline-none focus:border-blue-700 text-center',
            'placeholder': 'СКАНИРУЙТЕ ПРОМОКОД СЮДА',
            'autofocus': 'autofocus'  # Курсор сразу встанет сюда
        })
    )

class CertificateUploadForm(forms.Form):
    # Поле для ввода Сертификата
    code = forms.CharField(
        label="",
        widget=forms.TextInput(attrs={
            'class': 'w-full p-4 text-3xl border-4 border-green-500 rounded-lg focus:outline-none focus:border-green-700 text-center',
            'placeholder': 'СКАНИРУЙТЕ СЕРТИФИКАТ СЮДА',
            'autofocus': 'autofocus'
        })
    )

from captcha.fields import CaptchaField # <--- Импорт для капчи

# ... (твои старые формы для менеджера оставь как есть) ...

class ClientForm(forms.Form):
    promo_code = forms.CharField(
        label="",
        widget=forms.TextInput(attrs={
            'placeholder': 'Например: NEW-YEAR-2025',
            'class': 'w-full px-4 py-3 rounded-lg bg-gray-50 border border-gray-300 focus:border-blue-500 focus:ring-2 focus:ring-opacity-50 focus:outline-none transition-all text-lg',
        })
    )
    captcha = CaptchaField(label="Введите символы с картинки")