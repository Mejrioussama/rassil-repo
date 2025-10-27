from django.db import models
from django.conf import settings
# from taggit.managers import TaggableManager  # Commented out until installed

class Artwork(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='artworks/')
    artist = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='artworks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # tags = TaggableManager(blank=True)  # Commented out until installed

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']
