from django.db import models
from django.templatetags.static import static


class Event(models.Model):
    """Represents a hall booking or event marked on the admin calendar."""

    COLOR_CHOICES = [
        ("#FF3B30", "Red"),
        ("#FF9500", "Orange"),
        ("#FFCC00", "Yellow"),
        ("#34C759", "Green"),
        ("#007AFF", "Blue"),
        ("#AF52DE", "Purple"),
        ("#8E8E93", "Gray"),
    ]

    HALL_CHOICES = [
        ("hall1", "Main Hall"),
        ("hall2", "Side Hall"),
    ]

    title = models.CharField(max_length=200)
    hall = models.CharField(max_length=10, choices=HALL_CHOICES, default="hall1")
    date = models.DateField(db_index=True)
    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)
    color = models.CharField(max_length=7, choices=COLOR_CHOICES, default="#007AFF")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "start_time", "created_at"]

    def __str__(self):
        return f"{self.title} ({self.date})"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "hall": self.hall,
            "hall_label": self.get_hall_display(),
            "date": self.date.isoformat(),
            "start_time": self.start_time.strftime("%H:%M") if self.start_time else "",
            "end_time": self.end_time.strftime("%H:%M") if self.end_time else "",
            "color": self.color,
            "notes": self.notes,
            "photos": [photo.to_dict() for photo in self.photos.all()],
        }


class EventPhoto(models.Model):
    """Photo attached to a calendar event or uploaded directly to the gallery."""

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="photos", null=True, blank=True
    )
    image = models.ImageField(upload_to="event_photos/%Y/%m/", blank=True, null=True)
    static_path = models.CharField(max_length=255, blank=True)
    caption = models.CharField(max_length=200, blank=True)
    subcaption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return f"Photo for {self.event.title}" if self.event else (self.caption or "Gallery Photo")

    @property
    def display_url(self):
        if self.image:
            return self.image.url
        if self.static_path:
            return static(self.static_path)
        return ""

    def to_dict(self):
        return {
            "id": self.id,
            "url": self.display_url,
            "caption": self.caption,
            "subcaption": self.subcaption,
        }


class BookingBill(models.Model):
    """Itemized bill/invoice generated for an event booking."""

    bill_number = models.CharField(max_length=40, unique=True)
    event = models.ForeignKey(
        Event, on_delete=models.SET_NULL, null=True, blank=True, related_name="bills"
    )
    client_name = models.CharField(max_length=150)
    client_phone = models.CharField(max_length=30, blank=True)
    client_address = models.TextField(blank=True)
    event_date = models.DateField(null=True, blank=True)
    items_json = models.JSONField(default=list)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    advance_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance_due = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.bill_number} — {self.client_name}"


class ContactInquiry(models.Model):
    """Booking or general inquiry submitted from the public Contact Us page."""

    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    event_date = models.DateField(blank=True, null=True)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Contact inquiries"

    def __str__(self):
        return f"{self.name} ({self.phone})"

