from django.db import models

# Create your models here.
class UploadedDocument(models.Model):
    file = models.ImageField(upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    redacted_image = models.ImageField(upload_to='redacted/', null=True, blank=True)