"""
Library Admin Configuration – Campus Library Desk
Registers models in Django admin for superuser management.
"""

from django.contrib import admin
from .models import Book, IssueRecord, UserProfile, LoginAttempt


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role']
    list_filter = ['role']
    search_fields = ['user__username', 'user__email']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['book_id', 'title', 'author', 'total_copies', 'available_copies', 'created_at']
    list_filter = ['author']
    search_fields = ['book_id', 'title', 'author']


@admin.register(IssueRecord)
class IssueRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'book', 'issue_date', 'due_date', 'return_date', 'fine', 'status']
    list_filter = ['status', 'issue_date']
    search_fields = ['student__username', 'book__title']
    readonly_fields = ['fine']


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ['username', 'failed_attempts', 'locked_until', 'last_attempt']
    search_fields = ['username']
