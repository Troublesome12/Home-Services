
import io, qrcode
from django.views import View
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, ListView, DetailView, UpdateView
from django.urls import reverse, reverse_lazy
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Booking
from .forms import BookingForm
from utils.mixins import BreadcrumbsMixin

class BookingCreateView(LoginRequiredMixin, BreadcrumbsMixin, CreateView):
    model = Booking
    form_class = BookingForm
    template_name = "bookings/booking_form.html"
    success_url = reverse_lazy("booking-list")
    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.status = "Pending"
        return super().form_valid(form)
    
    def get_breadcrumbs(self):
        return [
            {"label": "Home", "url": reverse("home")},
            {"label": "Bookings"},
        ]

class BookingListView(LoginRequiredMixin, BreadcrumbsMixin, ListView):
    model = Booking
    template_name = "bookings/booking_list.html"
    context_object_name = "bookings"
    paginate_by = 10

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by("-created_at")
    
    def get_breadcrumbs(self):
        return [
            {"label": "Home", "url": reverse("home")},
            {"label": "Bookings"},
        ]

class BookingDetailView(LoginRequiredMixin, BreadcrumbsMixin, DetailView):
    model = Booking
    template_name = "bookings/booking_detail.html"
    context_object_name = "booking"

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        b = self.object
        ctx["breadcrumbs"] = [
            {"label": "Home", "url": reverse("home")},
            {"label": "Bookings", "url": reverse("booking-list")},
            {"label": "Booking Details"},
        ]
        return ctx

class BookingUpdateView(LoginRequiredMixin, UpdateView):
    model = Booking
    form_class = BookingForm
    template_name = "bookings/booking_form.html"
    success_url = reverse_lazy("booking-list")

class BookingConfirmView(LoginRequiredMixin, View):
    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, user=request.user)
        if booking.status != "Pending":
            messages.error(request, "Only pending bookings can be confirmed.")
            return redirect("booking-detail", pk=booking.pk)
        booking.status = "Confirmed"
        booking.save(update_fields=["status"])
        messages.success(request, "Booking confirmed.")
        return redirect("booking-detail", pk=booking.pk)

def booking_qr(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    payload = {"bookingId": booking.id, "userId": booking.user.id, "status": booking.status}
    img = qrcode.make(str(payload))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return HttpResponse(buf.getvalue(), content_type="image/png")
