import pyotp
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UsernameField
from django.utils.translation import gettext_lazy as _
from profiles.models import UserProfile

class TwoFactorAuthenticationForm(forms.Form):
    username = UsernameField(widget=forms.TextInput(attrs={"autofocus": True, "class": "form-control"}))
    password = forms.CharField(strip=False, widget=forms.PasswordInput(attrs={"class": "form-control"}))
    otp = forms.RegexField(
        label=_("One-time code"),
        regex=r"^\d{6}$",
        required=False,
        error_messages={"invalid": _("Enter the 6-digit code.")},
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "inputmode": "numeric",
            "autocomplete": "one-time-code",
            "pattern": r"\d{6}",
            "maxlength": "6",
        }),
    )

    error_messages = {
        "invalid_login": _("Please enter a correct username and password."),
        "inactive": _("This account is inactive."),
        "otp_required": _("Two-factor code is required."),
        "otp_invalid": _("Invalid or expired two-factor code."),
    }

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    # --- helper: get the profile no matter the related_name or existence
    @staticmethod
    def _get_profile(user):
        prof = getattr(user, "userprofile", None) or getattr(user, "profile", None)
        if prof:
            return prof
        # Fallback: query
        return UserProfile.objects.filter(user=user).first()

    def clean(self):
        cleaned = super().clean()
        username = (cleaned.get("username") or "").strip()
        password = cleaned.get("password")
        otp = (cleaned.get("otp") or "").strip()

        user = authenticate(self.request, username=username, password=password)
        if user is None:
            raise forms.ValidationError(self.error_messages["invalid_login"], code="invalid_login")
        if not user.is_active:
            raise forms.ValidationError(self.error_messages["inactive"], code="inactive")

        profile = self._get_profile(user)

        # If no profile or 2FA not enabled -> allow password-only login
        if not profile or not getattr(profile, "totp_enabled", False):
            self.user_cache = user
            return cleaned

        # 2FA enabled -> require a valid OTP
        if not otp:
            self._show_otp_modal = True
            self._otp_first_prompt = True        # <— first time we’re prompting for OTP
            self.add_error("otp", self.error_messages["otp_required"])
            return cleaned

        secret = getattr(profile, "totp_secret", "") or ""
        if not secret or not pyotp.TOTP(secret).verify(otp, valid_window=1):
            self._show_otp_modal = True
            # no _otp_first_prompt here — this is a real error after user tried
            self.add_error("otp", self.error_messages["otp_invalid"])
            return cleaned

        self.user_cache = user
        return cleaned

    def get_user(self):
        return self.user_cache
