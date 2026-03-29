from django.urls import path

from .views import BlockedAwareLoginView, UserLogoutView, update_user_profile, user_list

app_name = "users"

urlpatterns = [
    path("login/", BlockedAwareLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("manage/", user_list, name="list"),
    path("manage/<int:user_id>/", update_user_profile, name="update"),
]
