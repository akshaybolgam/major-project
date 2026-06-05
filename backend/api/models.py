from django.conf import settings
from django.db import models


class Prediction(models.Model):
    """
    Store each profile prediction request and result.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="predictions",
    )
    username = models.CharField(max_length=255)
    bio = models.TextField(blank=True)
    tweets = models.TextField(blank=True)

    followers = models.IntegerField(default=0)
    following = models.IntegerField(default=0)
    tweet_count = models.IntegerField(default=0)
    profile_image_flag = models.BooleanField(default=False)
    account_age_days = models.IntegerField(default=0)
    platform = models.CharField(max_length=50, default="twitter")

    prediction_label = models.CharField(max_length=10)  # "Fake" or "Real"
    probability = models.FloatField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.username} - {self.prediction_label} ({self.probability:.2f})"

