from django import forms
from django.contrib.auth.models import User
from django.db import transaction
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.utils.text import slugify
from .models import Profile

class UserRegisterForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, required=True, label="Full Name")
    phone = forms.CharField(max_length=15, required=True)
    email = forms.EmailField()

    class Meta:
        model = User
        # We only need to declare fields we add, password fields are inherited.
        fields = ['full_name', 'phone', 'email'] 

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password2'].label = "Confirm password"

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if Profile.objects.filter(phone=phone).exists():
            raise forms.ValidationError("A user with this phone number already exists.")
        return phone

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)

        # Set first_name and last_name
        full_name = self.cleaned_data.get('full_name', '')
        name_parts = full_name.split(' ', 1)
        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        # Set the username to be the email address, as requested.
        user.username = self.cleaned_data['email']

        if commit:
            user.save()
            Profile.objects.create(user=user, phone=self.cleaned_data.get('phone'))

        return user

class LoginForm(AuthenticationForm):
    pass

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['phone', 'address_line_1', 'city', 'state', 'pincode']
        widgets = {
            'address_line_1': forms.Textarea(attrs={'rows': 3}),
        }