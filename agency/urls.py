from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),                     # Maps to http://127.0.0.1:8000/
    path('services/', views.services_view, name='services'),    # Maps to http://127.0.0.1:8000/services/
    path("services/web-development/", TemplateView.as_view(template_name="agency/web-development.html"), name="web-development"),
    path("services/app-development/", TemplateView.as_view(template_name="agency/app-development.html"), name="app-development"),
    path("services/online-it-training/", TemplateView.as_view(template_name="agency/online-it-training.html"), name="online-it-training"),
    path("services/digital-services/", TemplateView.as_view(template_name="agency/digital-services.html"), name="digital-services"),
    path('work/', views.work_view, name='work'),                # Maps to http://127.0.0.1:8000/work/
    path('about/', views.about_view, name='about'),             # Maps to http://127.0.0.1:8000/about/
    path('contact/', views.contact_view, name='contact'),       # Maps to http://127.0.0.1:8000/contact/
    path('contact/success/', views.success_view, name='success'),
]