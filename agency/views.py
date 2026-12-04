import logging
from smtplib import SMTPException

from django.shortcuts import render, redirect
from django.core.mail import EmailMessage
from django.conf import settings
from .models import (
    Service, PortfolioProject, TeamMember, Stat,
    HeroContent, ValueProposition, ContactMessage, ContactPageSettings
)
from .forms import ContactForm

logger = logging.getLogger(__name__)

def home_view(request):
    hero = HeroContent.objects.first()
    propositions = ValueProposition.objects.all()
    featured_projects = PortfolioProject.objects.filter(is_featured=True)[:2]

    return render(request, 'agency/home.html', {
        'hero': hero,
        'propositions': propositions,
        'featured_projects': featured_projects
    })

def services_view(request):
    services = Service.objects.all()
    return render(request, 'agency/services.html', {'services': services})

def work_view(request):
    projects = PortfolioProject.objects.all()
    categories = ['All', 'Web', 'App', 'E-commerce']

    return render(request, 'agency/work.html', {
        'projects': projects,
        'categories': categories
    })

def about_view(request):
    team = TeamMember.objects.all()
    stats = Stat.objects.all()
    return render(request, 'agency/about.html', {
        'team': team,
        'stats': stats
    })

def contact_view(request):
    page_settings = ContactPageSettings.objects.first()

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_msg = form.save()

            subject = f"New Project Inquiry from {contact_msg.name}"
            message_body = f"""
You have received a new message from your agency website!

Name: {contact_msg.name}
Email: {contact_msg.email}
Phone: {contact_msg.phone_number}
Project Type: {contact_msg.project_type}

Message:
{contact_msg.message}
"""
            email = EmailMessage(
                subject=subject,
                body=message_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[settings.CONTACT_EMAIL],
                reply_to=[contact_msg.email],
            )
            try:
                email.send(fail_silently=False)
            except (SMTPException, OSError):
                logger.error("Notification failed for saved inquiry %s", contact_msg.pk)

            return redirect('success')
    else:
        form = ContactForm()

    return render(request, 'agency/contact.html', {
        'form': form,
        'page_settings': page_settings
    })

def success_view(request):
    return render(request, 'agency/success.html')
