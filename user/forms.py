from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, UserChangeForm, PasswordChangeForm
from .models import User

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите ваш email',
            'autocomplete': 'email',
            'type': 'email',
            'id': 'id_email'
        }),
        required=True,
        label="Email"
    )
    
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите имя пользователя',
            'autocomplete': 'username',
            'type': 'text',
            'id': 'id_username'
        }),
        label="Имя пользователя",
        help_text="Только буквы, цифры и @/./+/-/_."
    )
    
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите пароль',
            'autocomplete': 'new-password',
            'type': 'password',
            'id': 'id_password1'
        }),
        label="Пароль",
        help_text=""
    )
    
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Повторите пароль',
            'autocomplete': 'new-password',
            'type': 'password',
            'id': 'id_password2'
        }),
        label="Подтверждение пароля",
        help_text=""
    )
    
    ROLE_CHOICES = [
        ('student', 'Ученик'),
        ('tutor', 'Репетитор'),
    ]
    
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-radio-input'
        }),
        label="Роль",
        required=True
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = None
        self.fields['email'].help_text = None
        self.fields['password1'].help_text = None
        self.fields['password2'].help_text = None

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        
        if role == 'student':
            cleaned_data['is_student'] = True
            cleaned_data['is_tutor'] = False
        elif role == 'tutor':
            cleaned_data['is_student'] = False
            cleaned_data['is_tutor'] = True
            
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data['role']
        
        if role == 'student':
            user.is_student = True
            user.is_tutor = False
        elif role == 'tutor':
            user.is_student = False
            user.is_tutor = True
            
        if commit:
            user.save()
        return user

class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите имя пользователя',
            'autocomplete': 'username',
            'type': 'text',
            'id': 'id_username'
        }),
        label="Имя пользователя"
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите пароль',
            'autocomplete': 'current-password',
            'type': 'password',
            'id': 'id_password'
        }),
        label="Пароль"
    )

class UserSettingsForm(UserChangeForm):
    password = None  # Исключаем поле пароля, так как для него есть отдельная форма
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите ваш email',
            'autocomplete': 'email',
            'type': 'email',
            'id': 'id_email'
        }),
        required=True,
        label="Email"
    )
    
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите имя пользователя',
            'autocomplete': 'username',
            'type': 'text',
            'id': 'id_username'
        }),
        label="Имя пользователя",
        help_text="Только буквы, цифры и @/./+/-/_."
    )

    first_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите ваше имя',
            'type': 'text',
            'id': 'id_first_name'
        }),
        required=False,
        label="Имя"
    )

    last_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control width-full',
            'placeholder': 'Введите вашу фамилию',
            'type': 'text',
            'id': 'id_last_name'
        }),
        required=False,
        label="Фамилия"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

class UserPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({
            'class': 'form-control width-full',
            'placeholder': 'Введите текущий пароль',
            'autocomplete': 'current-password',
            'type': 'password',
            'id': 'id_old_password'
        })
        self.fields['new_password1'].widget.attrs.update({
            'class': 'form-control width-full',
            'placeholder': 'Введите новый пароль',
            'autocomplete': 'new-password',
            'type': 'password',
            'id': 'id_new_password1'
        })
        self.fields['new_password2'].widget.attrs.update({
            'class': 'form-control width-full',
            'placeholder': 'Повторите новый пароль',
            'autocomplete': 'new-password',
            'type': 'password',
            'id': 'id_new_password2'
        })
        
        self.fields['old_password'].label = "Текущий пароль"
        self.fields['new_password1'].label = "Новый пароль"
        self.fields['new_password2'].label = "Подтверждение нового пароля"
