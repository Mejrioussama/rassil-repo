from django.db import models
from galerie_management.models import Artwork

class Emotion(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class ArtworkEmotion(models.Model):
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE, related_name='emotions')
    emotion = models.ForeignKey(Emotion, on_delete=models.CASCADE)
    score = models.FloatField(default=0.0) # Confidence score for the detected emotion

    class Meta:
        unique_together = ('artwork', 'emotion')
        ordering = ['-score']

    def __str__(self):
        return f"{self.artwork.title} - {self.emotion.name} ({self.score:.2f})"
