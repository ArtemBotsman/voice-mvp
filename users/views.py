from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import UserProfile

User = get_user_model()


def _get_profile(user):
    if not user.is_authenticated:
        return None
    return UserProfile.objects.filter(user=user).first()


class BlockedAwareLoginView(LoginView):
    template_name = "registration/login.html"

    def form_valid(self, form):
        user = form.get_user()
        profile = _get_profile(user)
        if profile and profile.is_blocked:
            form.add_error(None, "Пользователь заблокирован.")
            return self.form_invalid(form)
        return super().form_valid(form)


class UserLogoutView(LogoutView):
    pass


def _is_admin(user) -> bool:
    profile = _get_profile(user)
    return bool(user.is_authenticated and profile and not profile.is_blocked and profile.role == UserProfile.Roles.ADMIN)


@login_required
def user_list(request: HttpRequest) -> HttpResponse:
    if not _is_admin(request.user):
        return HttpResponseForbidden("Недостаточно прав.")

    users = User.objects.all().order_by("username")
    for user in users:
        UserProfile.objects.get_or_create(user=user)
    users = User.objects.select_related("profile").all().order_by("username")
    return render(request, "users/list.html", {"users": users, "roles": UserProfile.Roles.choices})


@login_required
@require_POST
def update_user_profile(request: HttpRequest, user_id: int) -> HttpResponse:
    if not _is_admin(request.user):
        return HttpResponseForbidden("Недостаточно прав.")

    target_user = get_object_or_404(User, id=user_id)
    profile, _ = UserProfile.objects.get_or_create(user=target_user)

    role = request.POST.get("role", profile.role)
    if role in dict(UserProfile.Roles.choices):
        profile.role = role

    profile.is_blocked = request.POST.get("is_blocked") == "on"
    profile.save(update_fields=["role", "is_blocked", "updated_at"])

    messages.success(request, "Профиль пользователя обновлен.")
    return redirect("users:list")
