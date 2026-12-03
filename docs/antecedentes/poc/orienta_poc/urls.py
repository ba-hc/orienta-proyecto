from django.urls import path
from . import views

urlpatterns = [path("", views.home, name="home"),
               path("process/<uuid:process_id>/", views.process_view, name="process"),
               path("logout/", views.end_session, name="logout")]
