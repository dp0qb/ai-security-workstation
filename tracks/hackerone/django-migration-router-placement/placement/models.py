from django.db import models
class Intake(models.Model):
    label = models.CharField(max_length=24)
