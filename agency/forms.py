from django import forms
from .models import ContactMessage

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone_number', 'project_type', 'message']
        widgets = {
            'phone_number': forms.TextInput(attrs={'type': 'tel'}),
            'message': forms.Textarea(attrs={'rows': 4, 'class': 'resize-y'}),
        }
