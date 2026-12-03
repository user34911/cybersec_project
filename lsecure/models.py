from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    credits = models.IntegerField(default=1000)
    recovery_pin = models.CharField(max_length=255)


class GambleHistory(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    bet_amount = models.IntegerField()

    player_roll = models.IntegerField()
    computer_roll = models.IntegerField()

    result = models.CharField(
        max_length=10
    )

    created = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} {self.result}"