from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Honeypot: hidden from people, but bots tend to fill it in.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your name", "maxlength": 100, "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com", "maxlength": 254, "autocomplete": "email"}),
            "subject": forms.TextInput(attrs={"class": "form-control", "placeholder": "What is this about?", "maxlength": 200}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "Write your message...", "maxlength": 5000}),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your full name.")
        return name

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Your message is too short (minimum 10 characters).")
        if len(message) > 5000:
            raise forms.ValidationError("Your message is too long (maximum 5000 characters).")
        return message

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Spam detected.")
        return ""

    def full_clean(self):
        super().full_clean()
        # Highlight invalid fields with Bootstrap's `is-invalid` class.
        if self.is_bound:
            for field_name in self.errors:
                field = self.fields.get(field_name)
                if field:
                    css = field.widget.attrs.get("class", "")
                    field.widget.attrs["class"] = f"{css} is-invalid".strip()
