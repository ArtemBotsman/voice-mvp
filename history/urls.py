from django.urls import path

from .views import record_detail, record_list

app_name = "history"

urlpatterns = [
    path("", record_list, name="list"),
    path("<uuid:record_id>/", record_detail, name="detail"),
]
