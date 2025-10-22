
from django.urls import path
from .views import BookingCreateView, BookingListView, BookingDetailView, BookingConfirmView, booking_qr

urlpatterns = [
    path("bookings/new/", BookingCreateView.as_view(), name="booking-new"),
    path("bookings/", BookingListView.as_view(), name="booking-list"),
    path("bookings/<int:pk>/", BookingDetailView.as_view(), name="booking-detail"),
    path("bookings/<int:pk>/confirm/", BookingConfirmView.as_view(), name="booking-confirm"),
    path("bookings/<int:pk>/qr/", booking_qr, name="booking-qr"),
]
