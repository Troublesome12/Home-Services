
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    name = models.CharField(max_length=120, blank=True)
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    language = models.CharField(max_length=64, blank=True)
    citizenship = models.CharField(max_length=64, blank=True)
    covid_vaccinated = models.BooleanField(null=True, blank=True)
    consent = models.JSONField(default=dict, blank=True)
    address = models.JSONField(null=True, blank=True)

    # Granular consents
    consent_marketing = models.BooleanField(default=False)
    consent_healthdata = models.BooleanField(default=False)
    consent_updated_at = models.DateTimeField(null=True, blank=True)
    consent_version = models.CharField(max_length=20, blank=True, default="v1")

    # 2FA
    totp_secret = models.CharField(max_length=64, blank=True, default="")
    totp_enabled = models.BooleanField(default=False)


    def set_consents(self, marketing: bool, health: bool, version: str = "v1"):
        self.consent_marketing = marketing
        self.consent_healthdata = health
        self.consent_updated_at = timezone.now()
        self.consent_version = version
