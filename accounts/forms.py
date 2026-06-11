from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import User

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'bio', 'profile_picture']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'class': 'cyber-input'}),
            'username': forms.TextInput(attrs={'class': 'cyber-input'}),
        }

class AdminUserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'bio', 'profile_picture', 'role', 'is_blocked']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'class': 'cyber-input'}),
            'username': forms.TextInput(attrs={'class': 'cyber-input'}),
            'email': forms.EmailInput(attrs={'class': 'cyber-input'}),
        }

class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'cyber-input'})
