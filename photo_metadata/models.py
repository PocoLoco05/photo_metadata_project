from django.db import models

class PhotoMetadata(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    date_taken = models.DateField()
    photographer = models.CharField(max_length=100)
    location = models.CharField(max_length=100)

