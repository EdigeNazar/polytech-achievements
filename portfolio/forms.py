from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .auth_utils import normalize_login_username
from .models import AVATAR_COLOR_CHOICES, Achievement, Profile
from .validators import validate_avatar_file, validate_certificate_file

class AchievementForm(forms.ModelForm):
    class Meta:
        model = Achievement
        fields = ['title', 'issuer', 'date_received', 'description', 'certificate_file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например, курс повышения квалификации или профессиональный сертификат'}),
            'issuer': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например, колледж, университет или учебный центр'}),
            'date_received': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Коротко опишите, за что было получено это достижение.'}),
            'certificate_file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.png,.jpg,.jpeg,.gif'}),
        }

    def clean_certificate_file(self):
        uploaded_file = self.cleaned_data['certificate_file']
        validate_certificate_file(uploaded_file)
        return uploaded_file


class DomainAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Доменный логин'
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Например, ivanov или ivanov@domain.local',
            'autocomplete': 'username',
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Пароль от доменной учётной записи',
            'autocomplete': 'current-password',
        })

    def clean(self):
        try:
            return super().clean()
        except ValidationError as error:
            username = normalize_login_username(
                self.cleaned_data.get('username') or self.data.get(self.username_field)
            )
            if username and User.objects.filter(username__iexact=username, is_active=False).exists():
                raise ValidationError(
                    'Учётная запись найдена, но ещё не подтверждена администратором.',
                    code='inactive',
                ) from error
            raise


class ProfileEditForm(forms.ModelForm):
    avatar_color = forms.ChoiceField(
        label='Цвет аватарки',
        choices=AVATAR_COLOR_CHOICES,
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Profile
        fields = ['job_title', 'bio', 'avatar', 'avatar_color']
        widgets = {
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Например, преподаватель сетевых технологий'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Расскажите о профессиональных интересах, курсах и сильных сторонах.'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control', 'accept': '.png,.jpg,.jpeg,.gif,.webp'}),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar in (None, False):
            return avatar
        validate_avatar_file(avatar)
        return avatar


class AchievementEditForm(forms.ModelForm):
    class Meta:
        model = Achievement
        fields = ['description']
        widgets = {
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Уточните детали достижения, чтобы оно выглядело убедительнее в портфолио.'}),
        }
