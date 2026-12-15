# Generated migration for Event.hall field

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("events", "0003_bookingbill_and_nullable_photo_event"),
    ]

    operations = [
        migrations.AddField(
            model_name="event",
            name="hall",
            field=models.CharField(
                choices=[("hall1", "Hall 1"), ("hall2", "Hall 2")],
                default="hall1",
                max_length=10,
            ),
        ),
    ]
