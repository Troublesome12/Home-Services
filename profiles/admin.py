from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "name",
        "language",
        "citizenship",
        "covid_vaccinated",
        "consent_updated_at",
    )
    list_filter = (
        "covid_vaccinated",
        "consent_marketing",
        "consent_healthdata",
    )
    search_fields = (
        "user__username", 
        "name", 
        "language", 
        "citizenship")
    readonly_fields = ("consent_updated_at", "consent_version")
    exclude = ("totp_secret",) 
