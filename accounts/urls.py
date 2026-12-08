
from django.urls import path
from dashboard import views

urlpatterns = [
    path('', views.login_view, name='login'),
]
