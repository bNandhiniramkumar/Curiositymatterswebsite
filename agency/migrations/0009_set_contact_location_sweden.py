from django.db import migrations, models


def update_contact_location(apps, schema_editor):
    settings = apps.get_model("agency", "ContactPageSettings")
    settings.objects.using(schema_editor.connection.alias).filter(
        location__in=("Stockholm, Göteborg", "Stockholm, Gotheborg")
    ).update(location="Sweden")


class Migration(migrations.Migration):
    dependencies = [("agency", "0008_update_contact_location")]

    operations = [
        migrations.AlterField(
            model_name="contactpagesettings",
            name="location",
            field=models.CharField(default="Sweden", max_length=100),
        ),
        migrations.RunPython(update_contact_location, migrations.RunPython.noop),
    ]
