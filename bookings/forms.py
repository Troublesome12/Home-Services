
from django import forms

from .models import Booking

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["type","preferred_date","duration_hours",
                  "package","service","address","notes"]
        widgets = {
            "type": forms.Select(attrs={"class":"form-select"}),
            "preferred_date": forms.DateInput(attrs={"type":"date","class":"form-control"}),  # date picker
            "duration_hours": forms.NumberInput(attrs={"class":"form-control","min":"0","step":"0.5"}),
            "package": forms.Select(attrs={"class":"form-select"}),
            "service": forms.Select(attrs={"class":"form-select"}),
            "address": forms.TextInput(attrs={"class":"form-control","placeholder":"123 Example St, Suburb"}),
            "notes": forms.Textarea(attrs={"class":"form-control","rows":3}),
        }
