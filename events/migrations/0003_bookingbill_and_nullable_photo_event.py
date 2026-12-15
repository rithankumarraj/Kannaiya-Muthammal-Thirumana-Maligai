# Generated migration for BookingBill and nullable EventPhoto.event

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("events", "0002_contactinquiry"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="eventphoto",
            options={"ordering": ["-uploaded_at", "-id"]},
        ),
        migrations.AlterField(
            model_name="eventphoto",
            name="event",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="photos",
                to="events.event",
            ),
        ),
        migrations.CreateModel(
            name="BookingBill",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("bill_number", models.CharField(max_length=40, unique=True)),
                ("client_name", models.CharField(max_length=150)),
                ("client_phone", models.CharField(blank=True, max_length=30)),
                ("client_address", models.TextField(blank=True)),
                ("event_date", models.DateField(blank=True, null=True)),
                ("items_json", models.JSONField(default=list)),
                ("subtotal", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("discount", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("total_amount", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("advance_paid", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("balance_due", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "event",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="bills",
                        to="events.event",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at", "-id"],
            },
        ),
    ]
