from django.db import migrations, models
class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name="Intake",fields=[
            ("id",models.AutoField(primary_key=True,serialize=False)),
            ("label",models.CharField(max_length=24)),
        ]),
    ]
