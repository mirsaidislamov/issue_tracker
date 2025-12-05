from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()

class MyUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='E-mail',
    )

    first_name = forms.CharField(
        max_length=50,
        required=False,
        label='Имя',
    )

    last_name = forms.CharField(
        max_length=100,
        required=False,
        label='Фамилия',
    )

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2', 'first_name', 'last_name', 'email']

    def clean(self):
        cleaned_data = super().clean()
        first_name = cleaned_data.get('first_name', '').strip()
        last_name = cleaned_data.get('last_name', '').strip()

        if not first_name and not last_name:
            raise ValidationError('Пожалуйста, укажите имя или фамилию')
        return cleaned_data

