from django.db import models

class PhotoMetadata(models.Model):
    title = models.CharField("Название", max_length=100)
    description = models.TextField("Описание")
    date_taken = models.DateField("Дата съёмки")
    photographer = models.CharField("Фотограф", max_length=100)
    location = models.CharField("Локация", max_length=100)

    class Meta:
        verbose_name = "Метаданные фотографии"
        verbose_name_plural = "Метаданные фотографий"
        unique_together = ('title', 'date_taken', 'photographer')

    def __str__(self):
        return f"{self.title} — {self.photographer}"
