from django.urls import path

from .views import main_page, upload_audio

app_name = "recognition"

urlpatterns = [
    path("", main_page, name="main"),
    path("upload/", upload_audio, name="upload"),
]
