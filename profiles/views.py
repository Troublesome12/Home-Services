import base64
from io import BytesIO
import pyotp, qrcode

from django.contrib import messages
from django.conf import settings
from django.views import View
from django.shortcuts import redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView, UpdateView
from django.urls import reverse_lazy, reverse
from .models import UserProfile
from .forms import UserProfileForm
from utils.mixins import BreadcrumbsMixin


def _qr_base64_for(secret: str, user, issuer: str) -> str:
    """Build otpauth URI and return a base64 PNG QR code."""
    uri = pyotp.TOTP(secret).provisioning_uri(
        name=user.email or user.username, issuer_name=issuer
    )
    img = qrcode.make(uri)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")

class ProfileView(LoginRequiredMixin, BreadcrumbsMixin, DetailView):
    model = UserProfile
    template_name = "profiles/profile.html"
    context_object_name = "profile"

    def get_object(self):
        obj, _ = UserProfile.objects.get_or_create(user=self.request.user)
        return obj
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        profile: UserProfile = self.object
        if not profile.totp_secret:
            profile.totp_secret = pyotp.random_base32()
            profile.save(update_fields=["totp_secret"])
        
        ctx["breadcrumbs"] = [
            {"label": "Home", "url": reverse("home")},
            {"label": "Profile"},
        ]
        issuer = getattr(settings, "SITE_NAME", "HomeServices")
        ctx["twofa_enabled"] = bool(profile.totp_enabled)
        ctx["twofa_secret"] = profile.totp_secret
        ctx["twofa_qr_base64"] = _qr_base64_for(profile.totp_secret, self.request.user, issuer)
        return ctx

class Profile2FAEnableView(LoginRequiredMixin, View):
    def post(self, request):
        otp = request.POST.get("otp", "")
        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        # Ensure a secret exists
        if not profile.totp_secret:
            profile.totp_secret = pyotp.random_base32()
            profile.save(update_fields=["totp_secret"])

        if pyotp.TOTP(profile.totp_secret).verify(otp, valid_window=1):
            if not profile.totp_enabled:
                profile.totp_enabled = True
                profile.save(update_fields=["totp_enabled"])
            messages.success(request, "Two-Factor Authentication enabled.")
        else:
            messages.error(request, "Invalid or expired code. Please try again.")

        return redirect("profile")

class Profile2FADisableView(LoginRequiredMixin, View):
    def post(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        profile.totp_enabled = False
        # Optional: rotate/clear secret so re-enable requires re-scan
        # prof.totp_secret = ""
        profile.save(update_fields=["totp_enabled"])  # or ["totp_enabled", "totp_secret"]
        messages.info(request, "Two-Factor Authentication disabled.")
        return redirect("profile")

class ProfileUpdateView(LoginRequiredMixin, BreadcrumbsMixin, UpdateView):
    template_name = "profiles/profile_form.html"
    form_class = UserProfileForm
    success_url = reverse_lazy("profile")

    def get_object(self):
        obj, _ = UserProfile.objects.get_or_create(user=self.request.user)
        return obj
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        b = self.object
        ctx["breadcrumbs"] = [
            {"label": "Home", "url": reverse("home")},
            {"label": "Profile", "url": reverse("profile")},
            {"label": "Edit Profile"},
        ]
        return ctx
