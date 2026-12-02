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
        if Provider.email_in_use(email):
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

class EmailChangeForm(forms.Form):
    new_email = forms.EmailField(label="New email")
    password = forms.CharField(
        widget=forms.PasswordInput, label="Current password"
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_new_email(self):
        email = Provider.normalize_email(self.cleaned_data["new_email"])
        if email == self.user.email:
            raise ValidationError("That is already your email address.")
        if Provider.email_in_use(email):
            raise ValidationError("An account with this email already exists.")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        if not self.user.check_password(password):
            raise ValidationError("Incorrect password.")
        return password


class ResendVerificationForm(forms.Form):
    email = forms.EmailField()