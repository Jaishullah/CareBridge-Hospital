from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("care", "0011_alter_user_role"),
        ("emergency", "0006_space_area"),
    ]

    operations = [
        migrations.AlterField(
            model_name="prescription",
            name="appointment",
            field=models.ForeignKey(
                to="care.appointment", null=True, blank=True, on_delete=models.PROTECT
            ),
        ),
        migrations.AddField(
            model_name="prescription",
            name="ed_visit",
            field=models.ForeignKey(
                to="emergency.visit", null=True, blank=True, on_delete=models.PROTECT
            ),
        ),
        migrations.AddConstraint(
            model_name="prescription",
            constraint=models.CheckConstraint(
                condition=(
                    models.Q(appointment__isnull=False, ed_visit__isnull=True)
                    | models.Q(appointment__isnull=True, ed_visit__isnull=False)
                ),
                name="rx_one_origin",
            ),
        ),
    ]
