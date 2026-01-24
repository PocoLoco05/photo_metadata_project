from django import forms
from .models import PhotoMetadata
#
# class PhotoMetadataForm(forms.ModelForm):
#     class Meta:
#         model = PhotoMetadata
#         fields = '__all__'
#
class UploadFileForm(forms.Form):
    file = forms.FileField()


class PhotoMetadataForm(forms.ModelForm):
    STORAGE_CHOICES = (
        ('db', 'Сохранить в базе данных'),
        ('json', 'Сохранить в JSON'),
    )

    storage = forms.ChoiceField(
        choices=STORAGE_CHOICES,
        widget=forms.RadioSelect,
        label='Куда сохранить данные'
    )

    class Meta:
        model = PhotoMetadata
        fields = ['title', 'description', 'date_taken', 'photographer', 'location']

    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 3:
            raise forms.ValidationError('Название должно быть не короче 3 символов')
        return title
