from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
 
from .models import Provider
 
 
class ProviderSignupForm(forms.Form):
    email = forms.EmailField()
    display_name = forms.CharField(max_length=50)
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
 
    def clean_email(self):
        email = Provider.normalize_email(self.cleaned_data["email"])
        from django.contrib.auth.models import User
        if User.objects.filter(username__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email
 
    def clean(self):
        data = super().clean()
        p1, p2 = data.get("password1"), data.get("password2")
 
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "Passwords do not match.")
        elif p1:
            try:
                validate_password(p1)
            except ValidationError as error:
                self.add_error("password1", error)
        return data
 
    def save(self):
        return Provider.create_provider(
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password1"],
            display_name=self.cleaned_data["display_name"],
        )
 
 
class ProviderLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
 
 
class DisplayNameForm(forms.Form):
    display_name = forms.CharField(max_length=50)