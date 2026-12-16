from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("emergency", "0005_space_cleaner_spaceevent")]

    operations = [
        migrations.AddField(
            model_name="space",
            name="area",
            field=models.CharField(blank=True, default="", max_length=80),
        ),
    ]
