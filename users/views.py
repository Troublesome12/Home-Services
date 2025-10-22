from django.contrib.auth.views import LoginView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView, View
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views.decorators.http import require_GET
from django.utils.decorators import method_decorator
from .forms import TwoFactorAuthenticationForm


class LoginWith2FAView(LoginView):
    template_name = "users/login.html"
    authentication_form = TwoFactorAuthenticationForm

    def form_invalid(self, form):
        ctx = self.get_context_data(form=form)
        ctx["show_otp_modal"] = bool(getattr(form, "_show_otp_modal", False))
        ctx["otp_first_prompt"] = bool(getattr(form, "_otp_first_prompt", False))
        return self.render_to_response(ctx)

class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = "users/register.html"
    success_url = reverse_lazy("login")

class LogoutView(View):
    def post(self, request):
        logout(request)
        return redirect("home")

    def get(self, request):  # optional: allow GET too
        logout(request)
        return redirect("home")
