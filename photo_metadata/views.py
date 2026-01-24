# import os
# from django.shortcuts import render, redirect
# from django.conf import settings
# from .forms import PhotoMetadataForm, UploadFileForm
# from .utils import save_to_file, validate_and_parse_file, DATA_DIR
#
# def metadata_form(request):
#     if request.method == 'POST':
#         form = PhotoMetadataForm(request.POST)
#         if form.is_valid():
#             data = form.cleaned_data
#             save_to_file(data, 'json')
#
#             return redirect('file_list')
#     else:
#         form = PhotoMetadataForm()
#     upload_form = UploadFileForm()
#     return render(request, 'photo_metadata/form.html', {'form': form, 'upload_form': upload_form})
#
# def upload_file(request):
#     message = ''
#     if request.method == 'POST':
#         form = UploadFileForm(request.POST, request.FILES)
#         if form.is_valid():
#             file = request.FILES['file']
#             filepath = os.path.join(DATA_DIR, file.name)
#             os.makedirs(DATA_DIR, exist_ok=True)
#             with open(filepath, 'wb+') as dest:
#                 for chunk in file.chunks():
#                     dest.write(chunk)
#             data = validate_and_parse_file(filepath)
#             if not data:
#                 os.remove(filepath)
#                 message = "File was deleted."
#             else:
#                 message = "File was successfully uploaded."
#     else:
#         form = UploadFileForm()
#     return render(request, 'photo_metadata/form.html', {'upload_form': form, 'message': message})
#
# def file_list(request):
#     if not os.path.exists(DATA_DIR):
#         return render(request, 'photo_metadata/file_list.html', {'files': [], 'message': 'Нет файлов.'})
#
#     files = [f for f in os.listdir(DATA_DIR) if f.endswith('.json')]
#     data_list = []
#
#     for file in files:
#         filepath = os.path.join(DATA_DIR, file)
#         data = validate_and_parse_file(filepath)
#         if data:
#             data_list.append({'filename': file, 'data': data})
#
#     message = '' if data_list else 'Нет валидных файлов.'
#     return render(request, 'photo_metadata/file_list.html', {'files': data_list, 'message': message})

import os

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q

from .forms import PhotoMetadataForm, UploadFileForm
from .models import PhotoMetadata
from .utils import save_to_file, validate_and_parse_file, DATA_DIR


# =========================
# Форма добавления данных
# =========================
def metadata_form(request):
    if request.method == 'POST':
        form = PhotoMetadataForm(request.POST)
        if form.is_valid():
            storage = form.cleaned_data.pop('storage')

            if storage == 'db':
                exists = PhotoMetadata.objects.filter(
                    title=form.cleaned_data['title'],
                    date_taken=form.cleaned_data['date_taken'],
                    photographer=form.cleaned_data['photographer']
                ).exists()

                if exists:
                    messages.error(request, 'Такая запись уже существует в базе данных')
                else:
                    PhotoMetadata.objects.create(**form.cleaned_data)
                    messages.success(request, 'Данные сохранены в базе данных')

            else:  # json
                save_to_file(form.cleaned_data, 'json')
                messages.success(request, 'Данные сохранены в файл JSON')

            return redirect('metadata_form')
    else:
        form = PhotoMetadataForm()

    upload_form = UploadFileForm()
    return render(request, 'photo_metadata/form.html', {
        'form': form,
        'upload_form': upload_form
    })


# =========================
# Загрузка JSON-файлов и импорт в БД
# =========================
def upload_file(request):
    message = ''
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            os.makedirs(DATA_DIR, exist_ok=True)
            filepath = os.path.join(DATA_DIR, file.name)

            # Сохраняем JSON на диск
            with open(filepath, 'wb+') as dest:
                for chunk in file.chunks():
                    dest.write(chunk)

            # Парсим JSON
            data = validate_and_parse_file(filepath)
            if not data:
                os.remove(filepath)
                message = 'Файл невалиден и был удалён'
            else:
                if isinstance(data, dict):
                    data = [data]
                created = 0
                skipped = 0
                for item in data:
                    exists = PhotoMetadata.objects.filter(
                        title=item['title'],
                        date_taken=item['date_taken'],
                        photographer=item['photographer']
                    ).exists()

                    if exists:
                        skipped += 1
                    else:
                        PhotoMetadata.objects.create(
                            title=item['title'],
                            description=item['description'],
                            date_taken=item['date_taken'],
                            photographer=item['photographer'],
                            location=item['location']
                        )
                        created += 1

                message = f'Импорт завершён: {created} записей добавлено, {skipped} пропущено (дубликаты)'

    else:
        form = UploadFileForm()

    return render(request, 'photo_metadata/upload.html', {
        'upload_form': form,
        'message': message
    })


# =========================
# Просмотр данных (БД или JSON)
# =========================
def metadata_list(request):
    source = request.GET.get('source', 'db')

    if source == 'db':
        data = PhotoMetadata.objects.all()
    else:
        data = []
        if os.path.exists(DATA_DIR):
            for file in os.listdir(DATA_DIR):
                if file.endswith('.json'):
                    parsed = validate_and_parse_file(os.path.join(DATA_DIR, file))
                    if parsed:
                        data.append(parsed)

    return render(request, 'photo_metadata/list.html', {
        'data': data,
        'source': source
    })


# =========================
# AJAX-поиск по БД
# =========================
def ajax_search(request):
    query = request.GET.get('q', '')
    results = PhotoMetadata.objects.filter(
        Q(title__icontains=query) |
        Q(description__icontains=query) |
        Q(photographer__icontains=query) |
        Q(location__icontains=query)
    )

    return JsonResponse(list(results.values()), safe=False)


# =========================
# Редактирование записи (БД)
# =========================
def edit_metadata(request, pk):
    obj = get_object_or_404(PhotoMetadata, pk=pk)

    if request.method == 'POST':
        form = PhotoMetadataForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запись успешно обновлена')
            return redirect('metadata_list')
    else:
        form = PhotoMetadataForm(instance=obj)

    return render(request, 'photo_metadata/edit.html', {'form': form})


# =========================
# Удаление записи (БД)
# =========================
def delete_metadata(request, pk):
    obj = get_object_or_404(PhotoMetadata, pk=pk)
    obj.delete()
    messages.success(request, 'Запись удалена')
    return redirect('metadata_list')