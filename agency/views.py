import json
import logging
from urllib.error import HTTPError
from urllib.request import Request, urlopen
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
        'featured_projects': featured_projects,
        'team': TeamMember.objects.all(),
        'stats': Stat.objects.all()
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

def send_inquiry_notification(email):
    if not settings.BREVO_API_KEY:
        return email.send(fail_silently=False)

    payload = {
        "sender": {"email": email.from_email},
        "to": [{"email": address} for address in email.to],
        "replyTo": {"email": email.reply_to[0]},
        "subject": email.subject,
        "textContent": email.body,
    }
    request = Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "api-key": settings.BREVO_API_KEY},
        method="POST",
    )
    with urlopen(request, timeout=settings.EMAIL_TIMEOUT):
        pass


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
                send_inquiry_notification(email)
            except HTTPError as error:
                logger.error("Email provider returned HTTP %s for inquiry %s", error.code, contact_msg.pk)
            except (SMTPException, OSError):
                logger.error("Notification failed for saved inquiry %s", contact_msg.pk)

            return redirect('success')
    else:
        form = ContactForm(initial={'project_type': request.GET.get('offer', '')[:100]})

    return render(request, 'agency/contact.html', {
        'form': form,
        'page_settings': page_settings
    })

def success_view(request):
    return render(request, 'agency/success.html')
