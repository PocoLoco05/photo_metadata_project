import os
from django.shortcuts import render, redirect
from django.conf import settings
from .forms import PhotoMetadataForm, UploadFileForm
from .utils import save_to_file, validate_and_parse_file, DATA_DIR

def metadata_form(request):
    if request.method == 'POST':
        form = PhotoMetadataForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            save_to_file(data, 'json')

            return redirect('file_list')
    else:
        form = PhotoMetadataForm()
    upload_form = UploadFileForm()
    return render(request, 'photo_metadata/form.html', {'form': form, 'upload_form': upload_form})

def upload_file(request):
    message = ''
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            filepath = os.path.join(DATA_DIR, file.name)
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(filepath, 'wb+') as dest:
                for chunk in file.chunks():
                    dest.write(chunk)
            data = validate_and_parse_file(filepath)
            if not data:
                os.remove(filepath)
                message = "Файл невалиден и был удалён."
            else:
                message = "Файл успешно загружен."
    else:
        form = UploadFileForm()
    return render(request, 'photo_metadata/form.html', {'upload_form': form, 'message': message})
    
def file_list(request):
    if not os.path.exists(DATA_DIR):
        return render(request, 'photo_metadata/file_list.html', {'files': [], 'message': 'Нет файлов.'})

    files = [f for f in os.listdir(DATA_DIR) if f.endswith(('.json', '.xml'))]
    data_list = []

    for file in files:
        filepath = os.path.join(DATA_DIR, file)
        data = validate_and_parse_file(filepath)
        if data:
            data_list.append({'filename': file, 'data': data})

    message = '' if data_list else 'Нет валидных файлов.'
    return render(request, 'photo_metadata/file_list.html', {'files': data_list, 'message': message})
