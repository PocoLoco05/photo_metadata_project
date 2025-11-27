from django import forms
from .models import PhotoMetadata

class PhotoMetadataForm(forms.ModelForm):
    class Meta:
        model = PhotoMetadata
        fields = '__all__'

class UploadFileForm(forms.Form):
    file = forms.FileField()
