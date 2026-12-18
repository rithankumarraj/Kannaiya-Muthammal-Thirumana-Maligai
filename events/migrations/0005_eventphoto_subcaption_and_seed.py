# Generated migration for EventPhoto subcaption, static_path, and initial venue photos

from django.db import migrations, models


def seed_initial_gallery_photos(apps, schema_editor):
    EventPhoto = apps.get_model("events", "EventPhoto")
    if not EventPhoto.objects.exists():
        EventPhoto.objects.create(
            static_path="events/images/hero-hall.jpg",
            caption="Kannaiya Muthammal Thirumana Maligai",
            subcaption="Venue Exterior",
        )
        EventPhoto.objects.create(
            static_path="events/images/hero-stage.jpg",
            caption="Main Mandapam Stage",
            subcaption="Main Hall",
        )


class Migration(migrations.Migration):

    dependencies = [
        ("events", "0004_event_hall"),
    ]

    operations = [
        migrations.AlterField(
            model_name="eventphoto",
            name="image",
            field=models.ImageField(blank=True, null=True, upload_to="event_photos/%Y/%m/"),
        ),
        migrations.AddField(
            model_name="eventphoto",
            name="static_path",
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AddField(
            model_name="eventphoto",
            name="subcaption",
            field=models.CharField(blank=True, max_length=200),
        ),
        migrations.RunPython(seed_initial_gallery_photos, migrations.RunPython.noop),
    ]
