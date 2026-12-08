from django.db import migrations, models


def update_legacy_locations(apps, schema_editor):
    contact_settings = apps.get_model("agency", "ContactPageSettings")
    contact_settings.objects.using(schema_editor.connection.alias).filter(
        location__in=("Mumbai, India", "Södertälje, Sweden", "Södertalje, Sweden")
    ).update(location="Stockholm, Göteborg")


class Migration(migrations.Migration):
    dependencies = [("agency", "0007_update_public_contact_email")]

    operations = [
        migrations.AlterField(
            model_name="contactpagesettings",
            name="location",
            field=models.CharField(default="Stockholm, Göteborg", max_length=100),
        ),
        migrations.RunPython(update_legacy_locations, migrations.RunPython.noop),
    ]
