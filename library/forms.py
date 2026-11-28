"""
Library Forms – Campus Library Desk
Django forms for login, book management, issue and return operations.
"""

from django import forms
from django.contrib.auth.models import User
from .models import Book, IssueRecord, UserProfile
from django.utils import timezone


class LoginForm(forms.Form):
    """
    Custom login form with username and password fields.
    Password field includes toggle visibility option via JavaScript.
    """
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your username',
            'autofocus': True,
        }),
        label='Username'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'id': 'password-field',
        }),
        label='Password'
    )


class BookForm(forms.ModelForm):
    """
    Form for librarians to add or edit books in the catalogue.
    Validates that available_copies does not exceed total_copies.
    """
    class Meta:
        model = Book
        fields = ['book_id', 'title', 'author', 'total_copies', 'available_copies']
        widgets = {
            'book_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. BK-001'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Book title'}),
            'author': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Author name'}),
            'total_copies': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'available_copies': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        total = cleaned_data.get('total_copies')
        available = cleaned_data.get('available_copies')
        if total is not None and available is not None:
            if available > total:
                raise forms.ValidationError(
                    "Available copies cannot exceed total copies."
                )
            if available < 0:
                raise forms.ValidationError(
                    "Available copies cannot be negative."
                )
        return cleaned_data


class IssuanceForm(forms.Form):
    """
    Form for students to issue a book.
    Librarians select the student; students can only issue for themselves.
    """
    book_id = forms.IntegerField(widget=forms.HiddenInput())


class ReturnForm(forms.Form):
    """
    Form for students to return a book.
    Return date is set by the student; fine is recalculated on the backend.
    """
    return_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
        }),
        label='Return Date',
        initial=timezone.now().date,
    )

    def clean_return_date(self):
        return_date = self.cleaned_data.get('return_date')
        today = timezone.now().date()
        if return_date > today:
            raise forms.ValidationError("Return date cannot be in the future.")
        return return_date


class StudentRegistrationForm(forms.ModelForm):
    """
    Basic registration form for new students (admin creates accounts via seed_data).
    """
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        min_length=8,
        label='Password'
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Confirm Password'
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm = cleaned_data.get('confirm_password')
        if password and confirm and password != confirm:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data
