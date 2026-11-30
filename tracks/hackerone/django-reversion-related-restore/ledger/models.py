from django.db import models
class Sheet(models.Model):
    name=models.CharField(max_length=40)
class Line(models.Model):
    name=models.CharField(max_length=40)
    sheet=models.ForeignKey(Sheet,related_name="entries",on_delete=models.CASCADE)
