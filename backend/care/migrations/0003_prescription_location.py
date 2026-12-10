from django.db import migrations, models
import django.db.models.deletion


def copy_campus(apps, schema_editor):
    prescriptions = apps.get_model("care", "Prescription").objects.using(schema_editor.connection.alias)
    for rx in prescriptions.select_related("appointment__slot").iterator():
        rx.location_id = rx.appointment.slot.location_id
        rx.save(update_fields=["location"])


class Migration(migrations.Migration):
    dependencies = [("care", "0002_medicine_alter_user_role_pharmacylot_prescription_and_more")]
    operations = [
        migrations.AddField(model_name="prescription", name="location",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, to="care.hospitallocation")),
        migrations.RunPython(copy_campus, migrations.RunPython.noop),
        migrations.AlterField(model_name="prescription", name="location",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="care.hospitallocation")),
    ]
