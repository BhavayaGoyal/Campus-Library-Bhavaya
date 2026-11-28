"""
Library Models – Campus Library Desk
Defines the database schema for the library management system.
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


class UserProfile(models.Model):
    """
    Extends Django's built-in User model to store role information.
    Role: 'student' or 'librarian'
    """
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('librarian', 'Librarian'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    def is_librarian(self):
        return self.role == 'librarian'

    def is_student(self):
        return self.role == 'student'


class LoginAttempt(models.Model):
    """
    Tracks failed login attempts per username for account lockout enforcement.
    After LOGIN_MAX_ATTEMPTS failures, the account is temporarily locked.
    """
    username = models.CharField(max_length=150, unique=True)
    failed_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_attempt = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.username} – {self.failed_attempts} failed attempts"

    def is_locked(self):
        """Check if the account is currently locked."""
        if self.locked_until and timezone.now() < self.locked_until:
            return True
        return False

    def increment_attempt(self):
        """
        Record a failed login attempt.
        Lock the account after LOGIN_MAX_ATTEMPTS failures.
        """
        from django.conf import settings
        max_attempts = getattr(settings, 'LOGIN_MAX_ATTEMPTS', 3)
        lockout_minutes = getattr(settings, 'LOGIN_LOCKOUT_MINUTES', 5)

        self.failed_attempts += 1
        if self.failed_attempts >= max_attempts:
            self.locked_until = timezone.now() + timedelta(minutes=lockout_minutes)
        self.save()

    def reset_attempts(self):
        """Reset the counter after a successful login."""
        self.failed_attempts = 0
        self.locked_until = None
        self.save()


class Book(models.Model):
    """
    Represents a book in the library catalogue.
    book_id is a human-readable unique identifier (e.g. BK-001).
    """
    book_id = models.CharField(max_length=20, unique=True, verbose_name="Book ID")
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['book_id']

    def __str__(self):
        return f"[{self.book_id}] {self.title} by {self.author}"

    def is_available(self):
        return self.available_copies > 0

    def save(self, *args, **kwargs):
        # Ensure available_copies never exceeds total_copies
        if self.available_copies > self.total_copies:
            self.available_copies = self.total_copies
        super().save(*args, **kwargs)


class IssueRecord(models.Model):
    """
    Records each book issue transaction.
    Status: 'issued' or 'returned'
    Fine is calculated on return (backend only, never trusted from browser).
    """
    STATUS_CHOICES = [
        ('issued', 'Issued'),
        ('returned', 'Returned'),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='issue_records')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='issue_records')
    issue_date = models.DateField(default=timezone.now)
    due_date = models.DateField()  # Automatically set to issue_date + 7 days
    return_date = models.DateField(null=True, blank=True)
    fine = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='issued')

    class Meta:
        ordering = ['-issue_date']

    def __str__(self):
        return f"{self.student.username} issued {self.book.title} on {self.issue_date}"

    def save(self, *args, **kwargs):
        # Auto-calculate due_date as issue_date + 7 days
        if not self.due_date:
            if isinstance(self.issue_date, str):
                from datetime import date
                issue = date.fromisoformat(self.issue_date)
            else:
                issue = self.issue_date
            self.due_date = issue + timedelta(days=7)
        super().save(*args, **kwargs)

    def is_overdue(self):
        """Return True if the book is overdue and not yet returned."""
        if self.status == 'issued':
            return timezone.now().date() > self.due_date
        return False

    def is_due_soon(self):
        """Return True if due within the next 2 days and not overdue."""
        if self.status == 'issued':
            today = timezone.now().date()
            return today <= self.due_date <= today + timedelta(days=2)
        return False

    @staticmethod
    def calculate_fine(due_date, return_date):
        """
        Backend fine calculation – never trust client-submitted values.
        Fine = Rs.2 per day late, capped at Rs.50.
        """
        from decimal import Decimal
        late_days = (return_date - due_date).days
        if late_days > 0:
            return min(Decimal(late_days * 2), Decimal('50.00'))
        return Decimal('0.00')
