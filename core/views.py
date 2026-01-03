from django.shortcuts import render
from .services import redeem_promo
from .forms import ClientForm
import openpyxl
import csv
from io import TextIOWrapper

def index(request):
    context = {}

    if request.method == 'POST':
        # Загружаем данные пользователя в форму
        form = ClientForm(request.POST)

        # 1. ПРОВЕРКА: Если форма валидна (значит и капча правильная!)
        if form.is_valid():
            user_code = form.cleaned_data['promo_code']

            # Пробуем выдать сертификат
            success, result = redeem_promo(user_code)

            if success:
                context['success'] = True
                context['certificate'] = result
                context['promo'] = user_code
            else:
                context['error'] = result
                context['last_input'] = user_code

        else:
            # Если капча неверная или код пустой
            context['error'] = "Неверно введены символы с картинки или ошибка ввода."
            context['last_input'] = request.POST.get('promo_code')

    else:
        # Если просто зашли на сайт — создаем пустую форму
        form = ClientForm()

    context['form'] = form
    return render(request, 'core/index.html', context)


def import_promo_codes(request):
    """
    Страница в админке для загрузки промокодов из Excel или CSV.
    """
    if not request.user.is_staff:
        # Защита: только персонал (администраторы) могут сюда заходить
        return render(request, '403.html', status=403)

    context = {}

    if request.method == 'POST':
        if 'excel_file' in request.FILES:
            file = request.FILES['excel_file']

            # Проверка типа файла
            if file.name.endswith('.xlsx'):
                # Обработка Excel
                return _handle_excel_import(request, file, context)
            elif file.name.endswith('.csv'):
                # Обработка CSV
                return _handle_csv_import(request, file, context)
            else:
                context['error'] = "Неподдерживаемый формат файла. Загрузите .xlsx или .csv."

    # Если это GET-запрос или ошибка, показываем форму загрузки
    return render(request, 'core/import_form.html', context)


# Вспомогательная функция для CSV
def _handle_csv_import(request, file, context):
    try:
        # Декодируем файл, чтобы читать его как текст
        wrapper = TextIOWrapper(file.file, encoding='utf-8')
        reader = csv.reader(wrapper)

        # Пропускаем заголовок (если есть)
        next(reader)

        # Получаем данные
        codes_to_save = [row[0] for row in reader if row and row[0].strip()]  # Берем только первый столбец

        return _save_codes_to_db(request, codes_to_save, context)

    except Exception as e:
        context['error'] = f"Ошибка при чтении CSV-файла: {e}"
        return render(request, 'core/import_form.html', context)


# Вспомогательная функция для Excel
def _handle_excel_import(request, file, context):
    try:
        # Загружаем рабочую книгу Excel
        workbook = openpyxl.load_workbook(file)
        sheet = workbook.active

        codes_to_save = []

        # Проходим по всем строкам (начиная со второй, чтобы пропустить заголовок)
        for row in sheet.iter_rows(min_row=2):
            cell_value = row[0].value  # Берем значение из первого столбца (A)
            if cell_value and str(cell_value).strip():
                codes_to_save.append(str(cell_value).strip())

        return _save_codes_to_db(request, codes_to_save, context)

    except Exception as e:
        context['error'] = f"Ошибка при чтении Excel-файла: {e}"
        return render(request, 'core/import_form.html', context)


# Вспомогательная функция для сохранения кодов в БД
def _save_codes_to_db(request, codes_to_save, context):
    # Используем bulk_create для быстрой вставки
    new_promos = [PromoCode(code=code, is_used=False) for code in set(codes_to_save)]

    # Пытаемся сохранить
    try:
        # Игнорируем дубликаты (они уже есть в БД)
        created_objects = PromoCode.objects.bulk_create(new_promos, ignore_conflicts=True)

        # Отчет
        total_in_file = len(codes_to_save)
        successfully_added = len(created_objects)
        duplicates_skipped = total_in_file - successfully_added

        context['success_report'] = {
            'total_in_file': total_in_file,
            'successfully_added': successfully_added,
            'duplicates_skipped': duplicates_skipped,
        }

    except Exception as e:
        context['error'] = f"Ошибка при сохранении в базу данных: {e}"

    return render(request, 'core/import_form.html', context)