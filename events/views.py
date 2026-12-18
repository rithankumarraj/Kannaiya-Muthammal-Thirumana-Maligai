import json
from datetime import date, time

from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_http_methods

from decimal import Decimal

from .models import BookingBill, ContactInquiry, Event, EventPhoto

ALLOWED_COLORS = {choice[0] for choice in Event.COLOR_CHOICES}


@cache_control(public=True, max_age=60, s_maxage=120)
def home(request):
    """Public home page with parallax hero banner and venue highlights."""
    recent_photos = EventPhoto.objects.select_related("event").order_by("-uploaded_at")[:6]
    return render(request, "events/home.html", {"recent_photos": recent_photos})


@cache_control(public=True, max_age=300, s_maxage=3600)
def halls(request):
    """Halls and facilities overview page."""
    return render(request, "events/halls.html")


@cache_control(public=True, max_age=60, s_maxage=120)
def gallery(request):
    """Public photo gallery powered by admin-uploaded event photos."""
    photos = EventPhoto.objects.select_related("event").order_by("-uploaded_at")
    return render(request, "events/gallery.html", {"photos": photos})


def availability(request):
    """Public date-checker availability page with inline contact form."""
    submitted = False
    error = ""
    checked_date = ""

    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        phone = (request.POST.get("phone") or "").strip()
        email = (request.POST.get("email") or "").strip()
        event_date_str = (request.POST.get("event_date") or "").strip()
        message = (request.POST.get("message") or "").strip()
        checked_date = event_date_str

        if not name or not phone:
            error = "Please enter your name and phone number."
        else:
            parsed_date = None
            if event_date_str:
                try:
                    parsed_date = date.fromisoformat(event_date_str)
                except ValueError:
                    error = "Please choose a valid date."
            if not error:
                ContactInquiry.objects.create(
                    name=name,
                    phone=phone,
                    email=email,
                    event_date=parsed_date,
                    message=message,
                )
                submitted = True

    return render(
        request,
        "events/availability.html",
        {"submitted": submitted, "error": error, "checked_date": checked_date},
    )


@cache_control(public=True, max_age=300, s_maxage=3600)
def about(request):
    """About Us page."""
    return render(request, "events/about.html")


def contact(request):
    """Contact Us & booking inquiry page."""
    submitted = False
    error = ""
    prefill_date = request.GET.get("date", "")

    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        phone = (request.POST.get("phone") or "").strip()
        email = (request.POST.get("email") or "").strip()
        event_date_str = (request.POST.get("event_date") or "").strip()
        message = (request.POST.get("message") or "").strip()

        if not name or not phone:
            error = "Please enter your name and phone number."
        else:
            parsed_date = None
            if event_date_str:
                try:
                    parsed_date = date.fromisoformat(event_date_str)
                except ValueError:
                    error = "Please choose a valid date."

            if not error:
                ContactInquiry.objects.create(
                    name=name,
                    phone=phone,
                    email=email,
                    event_date=parsed_date,
                    message=message,
                )
                submitted = True
                prefill_date = ""

    return render(
        request,
        "events/contact.html",
        {"submitted": submitted, "error": error, "prefill_date": prefill_date},
    )


@require_http_methods(["GET"])
def api_public_availability(request):
    """Read-only public availability endpoint (exposes only hall & time slots, no private names/notes)."""
    date_str = (request.GET.get("date") or "").strip()
    if date_str:
        try:
            target_date = date.fromisoformat(date_str)
        except ValueError:
            return JsonResponse({"error": "Invalid date format."}, status=400)
        events = Event.objects.filter(date=target_date).only(
            "date", "hall", "start_time", "end_time"
        )
    else:
        try:
            year = int(request.GET.get("year", date.today().year))
            month = int(request.GET.get("month", date.today().month))
        except ValueError:
            return JsonResponse({"error": "Invalid year or month."}, status=400)
        events = Event.objects.filter(date__year=year, date__month=month).only(
            "date", "hall", "start_time", "end_time"
        )

    bookings = [
        {
            "date": ev.date.isoformat(),
            "hall": ev.hall,
            "hall_label": ev.get_hall_display(),
            "start_time": ev.start_time.strftime("%H:%M") if ev.start_time else "",
            "end_time": ev.end_time.strftime("%H:%M") if ev.end_time else "",
        }
        for ev in events
    ]
    return JsonResponse({"bookings": bookings})


def admin_login(request):
    """User-friendly custom admin sign-in page."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("admin_dashboard")

    error = ""
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            next_url = request.GET.get("next") or "admin_dashboard"
            return redirect(next_url)
        error = "Invalid username or password."

    return render(request, "events/admin_login.html", {"error": error})


def admin_logout(request):
    """Sign out of the custom admin panel."""
    logout(request)
    return redirect("admin_login")


def _require_staff(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            if request.path.startswith("/admin/calendar/api/"):
                return JsonResponse({"error": "Authentication required."}, status=401)
            return redirect("admin_login")
        return view_func(request, *args, **kwargs)
    return wrapper


@_require_staff
def admin_dashboard(request):
    """BookMyShow-style event booking page in the admin panel."""
    return render(
        request,
        "events/admin_booking.html",
        {
            "active_page": "booking",
            "color_choices": Event.COLOR_CHOICES,
        },
    )


@_require_staff
def admin_photos(request):
    """Dedicated admin page to upload and manage Gallery photos."""
    if request.method == "POST":
        event_id = request.POST.get("event_id") or None
        caption = (request.POST.get("caption") or "").strip()
        subcaption = (request.POST.get("subcaption") or "").strip()
        linked_event = Event.objects.filter(pk=event_id).first() if event_id else None
        for uploaded in request.FILES.getlist("photos"):
            EventPhoto.objects.create(
                event=linked_event,
                image=uploaded,
                caption=caption,
                subcaption=subcaption,
            )
        return redirect("admin_photos")

    photos = EventPhoto.objects.select_related("event").order_by("-uploaded_at", "-id")
    events = Event.objects.order_by("-date")
    return render(
        request,
        "events/admin_photos.html",
        {
            "active_page": "photos",
            "photos": photos,
            "events": events,
        },
    )


@_require_staff
@require_http_methods(["POST"])
def api_photo_update(request, photo_id):
    """Update caption and subcaption of a gallery photo."""
    photo = get_object_or_404(EventPhoto, pk=photo_id)
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON."}, status=400)

    photo.caption = (data.get("caption") or "").strip()
    photo.subcaption = (data.get("subcaption") or "").strip()
    photo.save(update_fields=["caption", "subcaption"])
    return JsonResponse({"photo": photo.to_dict()})


@_require_staff
def admin_billing(request):
    """Dedicated admin page to generate, save, and print booking bills."""
    events = Event.objects.order_by("-date")
    bills = BookingBill.objects.select_related("event").all()
    selected_event_id = request.GET.get("event_id")
    try:
        selected_event_id = int(selected_event_id) if selected_event_id else None
    except ValueError:
        selected_event_id = None

    last_bill = BookingBill.objects.order_by("-id").first()
    next_num = (last_bill.id + 1) if last_bill else 1
    next_bill_number = f"INV-{date.today().year}-{next_num:04d}"

    return render(
        request,
        "events/admin_billing.html",
        {
            "active_page": "billing",
            "events": events,
            "bills": bills,
            "selected_event_id": selected_event_id,
            "next_bill_number": next_bill_number,
        },
    )


@_require_staff
@require_http_methods(["POST"])
def api_billing_save(request):
    """Save or update a BookingBill."""
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON."}, status=400)

    client_name = (data.get("client_name") or "").strip()
    bill_number = (data.get("bill_number") or "").strip()
    if not client_name or not bill_number:
        return JsonResponse({"error": "Client name and bill number are required."}, status=400)

    items = data.get("items") or []
    subtotal = sum(Decimal(str(it.get("amount") or 0)) for it in items)
    discount = Decimal(str(data.get("discount") or 0))
    total_amount = max(Decimal("0"), subtotal - discount)
    advance_paid = Decimal(str(data.get("advance_paid") or 0))
    balance_due = max(Decimal("0"), total_amount - advance_paid)

    event_date_str = data.get("event_date")
    parsed_date = None
    if event_date_str:
        try:
            parsed_date = date.fromisoformat(event_date_str)
        except ValueError:
            parsed_date = None

    event_obj = None
    if data.get("event_id"):
        event_obj = Event.objects.filter(pk=data.get("event_id")).first()

    bill, _ = BookingBill.objects.update_or_create(
        bill_number=bill_number,
        defaults={
            "event": event_obj,
            "client_name": client_name,
            "client_phone": (data.get("client_phone") or "").strip(),
            "client_address": (data.get("client_address") or "").strip(),
            "event_date": parsed_date,
            "items_json": items,
            "subtotal": subtotal,
            "discount": discount,
            "total_amount": total_amount,
            "advance_paid": advance_paid,
            "balance_due": balance_due,
            "notes": (data.get("notes") or "").strip(),
        },
    )
    return JsonResponse({"id": bill.id, "bill_number": bill.bill_number})


@_require_staff
@require_http_methods(["DELETE"])
def api_billing_delete(request, bill_id):
    """Delete a saved bill."""
    bill = get_object_or_404(BookingBill, pk=bill_id)
    bill.delete()
    return JsonResponse({"deleted": True, "id": bill_id})


@_require_staff
def admin_calendar(request):
    """Apple Calendar-inspired minimalist calendar page inside the admin panel."""
    return render(
        request,
        "events/admin_calendar.html",
        {
            "active_page": "calendar",
            "color_choices": Event.COLOR_CHOICES,
        },
    )


@_require_staff
def admin_inquiries(request):
    """Dedicated admin page to view and manage customer inquiries from Contact Us."""
    inquiries = ContactInquiry.objects.all()
    return render(
        request,
        "events/admin_inquiries.html",
        {
            "active_page": "inquiries",
            "inquiries": inquiries,
        },
    )


@_require_staff
@require_http_methods(["DELETE"])
def api_inquiry_delete(request, inquiry_id):
    """Delete a customer inquiry."""
    inquiry = get_object_or_404(ContactInquiry, pk=inquiry_id)
    inquiry.delete()
    return JsonResponse({"deleted": True, "id": inquiry_id})


def _parse_time(value):
    if not value:
        return None
    parts = value.strip().split(":")
    if len(parts) < 2:
        return None
    return time(int(parts[0]), int(parts[1]))


def _times_overlap(s1, e1, s2, e2):
    """Return True if two time intervals on the same date & hall overlap."""
    start1 = s1 or time(0, 0)
    end1 = e1 or time(23, 59)
    start2 = s2 or time(0, 0)
    end2 = e2 or time(23, 59)
    return start1 < end2 and start2 < end1


def _find_hall_conflict(event_date, hall, start_time, end_time, exclude_id=None):
    qs = Event.objects.filter(date=event_date, hall=hall)
    if exclude_id is not None:
        qs = qs.exclude(pk=exclude_id)
    for existing in qs:
        if _times_overlap(start_time, end_time, existing.start_time, existing.end_time):
            return existing
    return None


def _extract_payload(request):
    if request.content_type and request.content_type.startswith("application/json"):
        try:
            return json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return {}
    return request.POST


@_require_staff
@require_http_methods(["GET", "POST"])
def api_events(request):
    """List events for a month (GET) or create a new event with optional photos (POST)."""
    if request.method == "GET":
        try:
            year = int(request.GET.get("year", date.today().year))
            month = int(request.GET.get("month", date.today().month))
        except ValueError:
            return JsonResponse({"error": "Invalid year or month."}, status=400)

        events = (
            Event.objects.filter(date__year=year, date__month=month)
            .prefetch_related("photos")
        )
        return JsonResponse({"events": [event.to_dict() for event in events]})

    data = _extract_payload(request)
    title = (data.get("title") or "").strip()
    date_str = (data.get("date") or "").strip()

    if not title or not date_str:
        return JsonResponse({"error": "Title and date are required."}, status=400)

    try:
        event_date = date.fromisoformat(date_str)
        start_time = _parse_time(data.get("start_time"))
        end_time = _parse_time(data.get("end_time"))
    except ValueError:
        return JsonResponse({"error": "Invalid date or time format."}, status=400)

    color = data.get("color") or "#007AFF"
    if color not in ALLOWED_COLORS:
        color = "#007AFF"

    hall = data.get("hall") or "hall1"
    if hall not in {"hall1", "hall2"}:
        hall = "hall1"

    conflict = _find_hall_conflict(event_date, hall, start_time, end_time)
    if conflict:
        hall_name = dict(Event.HALL_CHOICES).get(hall, hall)
        return JsonResponse(
            {"error": f"{hall_name} is already booked during this time ({conflict.title})."},
            status=400,
        )

    event = Event.objects.create(
        title=title,
        hall=hall,
        date=event_date,
        start_time=start_time,
        end_time=end_time,
        color=color,
        notes=(data.get("notes") or "").strip(),
    )

    for uploaded in request.FILES.getlist("photos"):
        EventPhoto.objects.create(event=event, image=uploaded)

    event.refresh_from_db()
    return JsonResponse({"event": event.to_dict()}, status=201)


@_require_staff
@require_http_methods(["POST", "PUT", "PATCH", "DELETE"])
def api_event_detail(request, event_id):
    """Update or delete an existing event."""
    event = get_object_or_404(Event, pk=event_id)

    if request.method == "DELETE":
        event.delete()
        return JsonResponse({"deleted": True, "id": event_id})

    data = _extract_payload(request)
    title = (data.get("title") or "").strip()
    date_str = (data.get("date") or "").strip()

    if not title or not date_str:
        return JsonResponse({"error": "Title and date are required."}, status=400)

    try:
        event.date = date.fromisoformat(date_str)
        event.start_time = _parse_time(data.get("start_time"))
        event.end_time = _parse_time(data.get("end_time"))
    except ValueError:
        return JsonResponse({"error": "Invalid date or time format."}, status=400)

    color = data.get("color") or event.color
    if color in ALLOWED_COLORS:
        event.color = color

    hall = data.get("hall")
    if hall in {"hall1", "hall2"}:
        event.hall = hall

    conflict = _find_hall_conflict(
        event.date, event.hall, event.start_time, event.end_time, exclude_id=event.id
    )
    if conflict:
        hall_name = dict(Event.HALL_CHOICES).get(event.hall, event.hall)
        return JsonResponse(
            {"error": f"{hall_name} is already booked during this time ({conflict.title})."},
            status=400,
        )

    event.title = title
    event.notes = (data.get("notes") or "").strip()
    event.save()

    for uploaded in request.FILES.getlist("photos"):
        EventPhoto.objects.create(event=event, image=uploaded)

    event.refresh_from_db()
    return JsonResponse({"event": event.to_dict()})


@_require_staff
@require_http_methods(["POST"])
def api_event_photos(request, event_id):
    """Attach one or more photos to an existing event."""
    event = get_object_or_404(Event, pk=event_id)
    files = request.FILES.getlist("photos")
    if not files:
        return JsonResponse({"error": "No photos provided."}, status=400)

    created = [
        EventPhoto.objects.create(event=event, image=uploaded).to_dict()
        for uploaded in files
    ]
    return JsonResponse({"photos": created}, status=201)


@_require_staff
@require_http_methods(["DELETE"])
def api_photo_delete(request, photo_id):
    """Delete an attached event photo."""
    photo = get_object_or_404(EventPhoto, pk=photo_id)
    if photo.image:
        photo.image.delete(save=False)
    photo.delete()
    return JsonResponse({"deleted": True, "id": photo_id})
