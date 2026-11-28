"""
Library Views – Campus Library Desk
All application logic lives here, following Django's MVT architecture.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.conf import settings
from decimal import Decimal
from datetime import timedelta

from .models import Book, IssueRecord, UserProfile, LoginAttempt
from .forms import LoginForm, BookForm, ReturnForm, StudentRegistrationForm
from .decorators import login_required_custom, librarian_required, student_required


# ---------------------------------------------------------------------------
# Helper: determine where to redirect after login based on role
# ---------------------------------------------------------------------------

def get_dashboard_url(user):
    try:
        if user.profile.is_librarian():
            return 'librarian_dashboard'
        return 'student_dashboard'
    except Exception:
        return 'student_dashboard'


# ===========================================================================
# AUTH VIEWS
# ===========================================================================

def login_view(request):
    """
    Custom login view with account lockout after LOGIN_MAX_ATTEMPTS failed tries.
    Resets the counter on successful login.
    """
    # Redirect already-authenticated users to their dashboard
    if request.user.is_authenticated:
        return redirect(get_dashboard_url(request.user))

    form = LoginForm()
    lockout_msg = None

    if request.method == 'POST':
        form = LoginForm(request.POST)
        username = request.POST.get('username', '').strip()

        if form.is_valid():
            # Check lockout status before attempting authentication
            attempt_record, _ = LoginAttempt.objects.get_or_create(username=username)

            if attempt_record.is_locked():
                remaining = int((attempt_record.locked_until - timezone.now()).total_seconds() / 60) + 1
                lockout_msg = (
                    f"Account temporarily locked due to too many failed attempts. "
                    f"Please try again in {remaining} minute(s)."
                )
                return render(request, 'login.html', {
                    'form': form,
                    'lockout_msg': lockout_msg,
                })

            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                # Successful login – reset failed-attempt counter and start session
                attempt_record.reset_attempts()
                login(request, user)
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                return redirect(get_dashboard_url(user))
            else:
                # Failed login – increment counter
                attempt_record.increment_attempt()
                remaining_attempts = settings.LOGIN_MAX_ATTEMPTS - attempt_record.failed_attempts

                if attempt_record.is_locked():
                    lockout_msg = (
                        "Your account has been temporarily locked for "
                        f"{settings.LOGIN_LOCKOUT_MINUTES} minute(s) due to too many failed login attempts."
                    )
                    messages.error(request, lockout_msg)
                elif remaining_attempts > 0:
                    messages.error(
                        request,
                        f"Invalid username or password. "
                        f"{remaining_attempts} attempt(s) remaining before account lock."
                    )
                else:
                    messages.error(request, "Invalid username or password.")

    return render(request, 'login.html', {'form': form, 'lockout_msg': lockout_msg})


def logout_view(request):
    """Log out the current user and redirect to login page."""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


# ===========================================================================
# REDIRECT ROOT
# ===========================================================================

@login_required_custom
def home_redirect(request):
    """Redirect '/' to the appropriate dashboard based on user role."""
    return redirect(get_dashboard_url(request.user))


# ===========================================================================
# STUDENT DASHBOARD
# ===========================================================================

@login_required_custom
@student_required
def student_dashboard(request):
    """
    Student dashboard showing personal issue statistics and book list.
    Students see only their own records.
    """
    student = request.user
    today = timezone.now().date()

    # Fetch all issue records for this student
    all_records = IssueRecord.objects.filter(student=student).select_related('book')

    # Statistics
    active_records = all_records.filter(status='issued')
    total_issued = active_records.count()
    overdue_books = [r for r in active_records if r.is_overdue()]
    due_soon_books = [r for r in active_records if r.is_due_soon() and not r.is_overdue()]
    total_fine = all_records.aggregate(total=Sum('fine'))['total'] or Decimal('0.00')

    context = {
        'student': student,
        'all_records': all_records,
        'total_issued': total_issued,
        'overdue_count': len(overdue_books),
        'due_soon_count': len(due_soon_books),
        'total_fine': total_fine,
        'today': today,
    }
    return render(request, 'student_dashboard.html', context)


# ===========================================================================
# LIBRARIAN DASHBOARD
# ===========================================================================

@login_required_custom
@librarian_required
def librarian_dashboard(request):
    """
    Librarian dashboard with full library statistics and all issue records.
    Supports search and status filters.
    """
    today = timezone.now().date()

    # --- Statistics ---
    total_books = Book.objects.count()
    total_copies = Book.objects.aggregate(t=Sum('total_copies'))['t'] or 0
    available_copies = Book.objects.aggregate(t=Sum('available_copies'))['t'] or 0
    currently_issued = IssueRecord.objects.filter(status='issued').count()
    total_students = User.objects.filter(profile__role='student').count()

    # Count overdue: issued and due_date < today
    overdue_count = IssueRecord.objects.filter(
        status='issued', due_date__lt=today
    ).count()

    # --- All records (for summary insights) & Filtered records (for table) ---
    all_records = IssueRecord.objects.select_related('student', 'book').all()
    records = all_records

    students = User.objects.filter(profile__role='student').order_by('first_name', 'username')

    search_q = request.GET.get('q', '').strip()
    student_filter = request.GET.get('student', '').strip()
    status_filter = request.GET.get('status', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if search_q:
        records = records.filter(
            Q(student__username__icontains=search_q) |
            Q(student__first_name__icontains=search_q) |
            Q(student__last_name__icontains=search_q) |
            Q(book__title__icontains=search_q) |
            Q(book__book_id__icontains=search_q)
        )

    if student_filter:
        try:
            records = records.filter(student__id=int(student_filter))
        except ValueError:
            student_filter = ''

    if status_filter == 'issued':
        records = records.filter(status='issued')
    elif status_filter == 'returned':
        records = records.filter(status='returned')
    elif status_filter == 'overdue':
        records = records.filter(status='issued', due_date__lt=today)

    from datetime import date as dt_date
    if date_from:
        try:
            parsed_from = dt_date.fromisoformat(date_from)
            records = records.filter(issue_date__gte=parsed_from)
        except ValueError:
            date_from = ''

    if date_to:
        try:
            parsed_to = dt_date.fromisoformat(date_to)
            records = records.filter(issue_date__lte=parsed_to)
        except ValueError:
            date_to = ''

    has_active_filters = any([search_q, student_filter, status_filter, date_from, date_to])

    context = {
        'total_books': total_books,
        'total_copies': total_copies,
        'available_copies': available_copies,
        'currently_issued': currently_issued,
        'total_students': total_students,
        'overdue_count': overdue_count,
        'all_records': all_records,
        'records': records,
        'students': students,
        'search_q': search_q,
        'student_filter': student_filter,
        'status_filter': status_filter,
        'date_from': date_from,
        'date_to': date_to,
        'has_active_filters': has_active_filters,
        'today': today,
    }
    return render(request, 'librarian_dashboard.html', context)


# ===========================================================================
# BOOK CATALOGUE
# ===========================================================================

@login_required_custom
def catalogue(request):
    """
    Book catalogue page.
    Librarians can add, edit, delete books.
    Students can search and view but not modify.
    """
    search_q = request.GET.get('q', '').strip()
    books = Book.objects.all()

    if search_q:
        books = books.filter(
            Q(book_id__icontains=search_q) |
            Q(title__icontains=search_q) |
            Q(author__icontains=search_q)
        )

    is_librarian = False
    try:
        is_librarian = request.user.profile.is_librarian()
    except Exception:
        pass

    context = {
        'books': books,
        'search_q': search_q,
        'is_librarian': is_librarian,
    }
    return render(request, 'catalogue.html', context)


# ===========================================================================
# BOOK MANAGEMENT (LIBRARIAN ONLY)
# ===========================================================================

@login_required_custom
@librarian_required
def add_book(request):
    """Librarian: Add a new book to the catalogue."""
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"Book '{form.cleaned_data['title']}' added successfully.")
            return redirect('catalogue')
    else:
        form = BookForm()

    return render(request, 'book_form.html', {'form': form, 'action': 'Add Book'})


@login_required_custom
@librarian_required
def edit_book(request, book_pk):
    """Librarian: Edit an existing book's details."""
    book = get_object_or_404(Book, pk=book_pk)

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, f"Book '{book.title}' updated successfully.")
            return redirect('catalogue')
    else:
        form = BookForm(instance=book)

    return render(request, 'book_form.html', {'form': form, 'action': 'Edit Book', 'book': book})


@login_required_custom
@librarian_required
def delete_book(request, book_pk):
    """
    Librarian: Delete a book only if no active issue records exist.
    Shows a confirmation page before deleting.
    """
    book = get_object_or_404(Book, pk=book_pk)
    active_issues = IssueRecord.objects.filter(book=book, status='issued').count()

    if request.method == 'POST':
        if active_issues > 0:
            messages.error(
                request,
                f"Cannot delete '{book.title}'. It has {active_issues} active issue record(s)."
            )
            return redirect('catalogue')
        book.delete()
        messages.success(request, f"Book '{book.title}' has been deleted.")
        return redirect('catalogue')

    return render(request, 'confirm_delete.html', {
        'book': book,
        'active_issues': active_issues,
    })


# ===========================================================================
# ISSUE BOOK
# ===========================================================================

@login_required_custom
@student_required
def issue_book(request, book_pk):
    """
    Student: Issue a book.
    Enforces all 7 rules:
      1. Book must have available copies.
      2. Student max 3 active issues.
      3. No duplicate active issue for same book.
      4. Due date = issue_date + 7 days (auto).
      5. Decrease available_copies by 1.
      6. Students can only issue for themselves.
      7. Prevents invalid/duplicate transactions.
    """
    book = get_object_or_404(Book, pk=book_pk)
    student = request.user
    today = timezone.now().date()

    # Validate before showing confirmation
    errors = []

    # Rule 1: Book availability
    if not book.is_available():
        errors.append("This book is currently unavailable.")

    # Rule 2: Student issue limit
    active_count = IssueRecord.objects.filter(student=student, status='issued').count()
    if active_count >= 3:
        errors.append("You have reached the maximum limit of 3 issued books.")

    # Rule 3: Duplicate active issue
    already_issued = IssueRecord.objects.filter(
        student=student, book=book, status='issued'
    ).exists()
    if already_issued:
        errors.append("You have already issued this book.")

    if request.method == 'POST':
        # Re-validate on POST
        if errors:
            for err in errors:
                messages.error(request, err)
            return redirect('catalogue')

        # Use atomic transaction to prevent race conditions
        try:
            with transaction.atomic():
                # Lock the book row for update
                book_locked = Book.objects.select_for_update().get(pk=book_pk)

                # Re-check availability inside the transaction
                if book_locked.available_copies < 1:
                    messages.error(request, "This book is currently unavailable.")
                    return redirect('catalogue')

                # Create the issue record
                issue = IssueRecord(
                    student=student,
                    book=book_locked,
                    issue_date=today,
                )
                issue.due_date = today + timedelta(days=7)
                issue.save()

                # Decrease available copies
                book_locked.available_copies -= 1
                book_locked.save()

            messages.success(
                request,
                f"'{book.title}' has been issued successfully! "
                f"Please return it by {issue.due_date.strftime('%d %b %Y')}."
            )
            return redirect('student_dashboard')

        except Exception as e:
            messages.error(request, f"An error occurred: {str(e)}")
            return redirect('catalogue')

    # GET: Show confirmation page
    return render(request, 'issue_book.html', {
        'book': book,
        'errors': errors,
        'due_date': today + timedelta(days=7),
    })


# ===========================================================================
# RETURN BOOK
# ===========================================================================

@login_required_custom
@student_required
def return_book(request, issue_pk):
    """
    Student: Return a book and calculate fine on the backend.
    Fine = Rs.2 per day late, capped at Rs.50.
    Never trusts any fine value submitted by the browser.
    """
    issue = get_object_or_404(IssueRecord, pk=issue_pk, student=request.user)

    # Prevent double-return
    if issue.status == 'returned':
        messages.warning(request, "This book has already been returned.")
        return redirect('student_dashboard')

    today = timezone.now().date()
    form = ReturnForm(initial={'return_date': today})
    calculated_fine = None

    if request.method == 'POST':
        form = ReturnForm(request.POST)
        if form.is_valid():
            return_date = form.cleaned_data['return_date']

            # Validate: return date must not be before issue date
            if return_date < issue.issue_date:
                messages.error(request, "Return date cannot be before the issue date.")
                return render(request, 'return_book.html', {
                    'issue': issue, 'form': form, 'today': today
                })

            # Calculate fine strictly on the backend
            fine = IssueRecord.calculate_fine(issue.due_date, return_date)

            # Confirm step: check if user confirmed the return
            if request.POST.get('confirmed') == 'yes':
                try:
                    with transaction.atomic():
                        # Lock both issue and book for safe update
                        issue_locked = IssueRecord.objects.select_for_update().get(pk=issue_pk)
                        book_locked = Book.objects.select_for_update().get(pk=issue_locked.book.pk)

                        # Mark as returned
                        issue_locked.return_date = return_date
                        issue_locked.fine = fine
                        issue_locked.status = 'returned'
                        issue_locked.save()

                        # Restore available copy
                        book_locked.available_copies += 1
                        # Ensure we don't exceed total_copies
                        if book_locked.available_copies > book_locked.total_copies:
                            book_locked.available_copies = book_locked.total_copies
                        book_locked.save()

                    fine_msg = f" A fine of ₹{fine:.2f} has been recorded." if fine > 0 else ""
                    messages.success(
                        request,
                        f"'{issue_locked.book.title}' returned successfully.{fine_msg}"
                    )
                    return redirect('student_dashboard')

                except Exception as e:
                    messages.error(request, f"An error occurred: {str(e)}")
                    return redirect('student_dashboard')
            else:
                # Show confirmation with calculated fine
                calculated_fine = fine
                return render(request, 'return_book.html', {
                    'issue': issue,
                    'form': form,
                    'today': today,
                    'calculated_fine': calculated_fine,
                    'return_date': return_date,
                    'show_confirm': True,
                })

    return render(request, 'return_book.html', {
        'issue': issue,
        'form': form,
        'today': today,
    })


# ===========================================================================
# STUDENT REGISTRATION (LIBRARIAN ONLY)
# ===========================================================================

@login_required_custom
@librarian_required
def register_student(request):
    """
    Librarian: Register a new student account.
    Students cannot register themselves; librarians manage accounts.
    """
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            UserProfile.objects.create(user=user, role='student')
            messages.success(request, f"Student account '{user.username}' created successfully.")
            return redirect('librarian_dashboard')
    else:
        form = StudentRegistrationForm()

    return render(request, 'registration.html', {'form': form})


# ===========================================================================
# ABOUT PAGE
# ===========================================================================

@login_required_custom
def about(request):
    """Simple about/info page for the application."""
    return render(request, 'about.html')
