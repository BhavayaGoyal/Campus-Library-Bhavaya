"""
Seed Data Management Command – Campus Library Desk
Run with: python manage.py seed_data
Creates demo users, groups, and sample books for demonstration.
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from library.models import Book, UserProfile, IssueRecord
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal


DEMO_BOOKS = [
    {"book_id": "BK-001", "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "total_copies": 5, "available_copies": 5},
    {"book_id": "BK-002", "title": "To Kill a Mockingbird", "author": "Harper Lee", "total_copies": 4, "available_copies": 4},
    {"book_id": "BK-003", "title": "1984", "author": "George Orwell", "total_copies": 6, "available_copies": 6},
    {"book_id": "BK-004", "title": "Pride and Prejudice", "author": "Jane Austen", "total_copies": 3, "available_copies": 3},
    {"book_id": "BK-005", "title": "The Catcher in the Rye", "author": "J.D. Salinger", "total_copies": 4, "available_copies": 4},
    {"book_id": "BK-006", "title": "Brave New World", "author": "Aldous Huxley", "total_copies": 5, "available_copies": 5},
    {"book_id": "BK-007", "title": "The Lord of the Rings", "author": "J.R.R. Tolkien", "total_copies": 7, "available_copies": 7},
    {"book_id": "BK-008", "title": "Harry Potter and the Philosopher's Stone", "author": "J.K. Rowling", "total_copies": 8, "available_copies": 8},
    {"book_id": "BK-009", "title": "The Alchemist", "author": "Paulo Coelho", "total_copies": 6, "available_copies": 6},
    {"book_id": "BK-010", "title": "Animal Farm", "author": "George Orwell", "total_copies": 5, "available_copies": 5},
    {"book_id": "BK-011", "title": "The Da Vinci Code", "author": "Dan Brown", "total_copies": 4, "available_copies": 4},
    {"book_id": "BK-012", "title": "The Hitchhiker's Guide to the Galaxy", "author": "Douglas Adams", "total_copies": 3, "available_copies": 3},
    {"book_id": "BK-013", "title": "Sapiens: A Brief History of Humankind", "author": "Yuval Noah Harari", "total_copies": 5, "available_copies": 5},
    {"book_id": "BK-014", "title": "The Lean Startup", "author": "Eric Ries", "total_copies": 4, "available_copies": 4},
    {"book_id": "BK-015", "title": "Introduction to Algorithms", "author": "Thomas H. Cormen", "total_copies": 6, "available_copies": 6},
    {"book_id": "BK-016", "title": "Clean Code", "author": "Robert C. Martin", "total_copies": 5, "available_copies": 5},
    {"book_id": "BK-017", "title": "The Pragmatic Programmer", "author": "David Thomas & Andrew Hunt", "total_copies": 4, "available_copies": 4},
    {"book_id": "BK-018", "title": "Design Patterns", "author": "Gang of Four", "total_copies": 3, "available_copies": 3},
    {"book_id": "BK-019", "title": "Wings of Fire", "author": "A.P.J. Abdul Kalam", "total_copies": 6, "available_copies": 6},
    {"book_id": "BK-020", "title": "The Psychology of Money", "author": "Morgan Housel", "total_copies": 5, "available_copies": 5},
]

DEMO_STUDENTS = [
    {"username": "student1", "password": "Student@123", "first_name": "Alex", "last_name": "Johnson", "email": "alex@example.com"},
    {"username": "student2", "password": "Student@123", "first_name": "Priya", "last_name": "Sharma", "email": "priya@example.com"},
    {"username": "student3", "password": "Student@123", "first_name": "Rahul", "last_name": "Verma", "email": "rahul@example.com"},
]

DEMO_LIBRARIAN = {
    "username": "librarian1",
    "password": "Librarian@123",
    "first_name": "Dr. Sarah",
    "last_name": "Mitchell",
    "email": "librarian@campus.edu",
}


class Command(BaseCommand):
    help = "Seed the database with demo users and sample books for Campus Library Desk."

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("╔══════════════════════════════════════╗"))
        self.stdout.write(self.style.MIGRATE_HEADING("║   Campus Library Desk – Seed Data    ║"))
        self.stdout.write(self.style.MIGRATE_HEADING("╚══════════════════════════════════════╝"))

        # ----- Create Librarian -----
        self._create_user(DEMO_LIBRARIAN, role='librarian')

        # ----- Create Students -----
        for student_data in DEMO_STUDENTS:
            self._create_user(student_data, role='student')

        # ----- Create Books -----
        books_created = 0
        for book_data in DEMO_BOOKS:
            book, created = Book.objects.get_or_create(
                book_id=book_data['book_id'],
                defaults=book_data,
            )
            if created:
                books_created += 1
                self.stdout.write(self.style.SUCCESS(f"  ✓ Book:    [{book.book_id}] {book.title}"))
            else:
                self.stdout.write(f"  ~ Book exists: [{book.book_id}] {book.title}")

        # ----- Create Sample Issue Records -----
        self._create_sample_issues()

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("═" * 44))
        self.stdout.write(self.style.SUCCESS("  Seed data loaded successfully!"))
        self.stdout.write(self.style.SUCCESS("═" * 44))
        self.stdout.write(self.style.WARNING("\n  Demo Credentials"))
        self.stdout.write("  Student:   student1 / Student@123")
        self.stdout.write("  Librarian: librarian1 / Librarian@123")
        self.stdout.write("")

    def _create_user(self, data, role):
        """Create a user with the given role if they don't already exist."""
        username = data['username']
        if User.objects.filter(username=username).exists():
            self.stdout.write(f"  ~ User exists:  {username} ({role})")
            return

        user = User.objects.create_user(
            username=username,
            password=data['password'],
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            email=data.get('email', ''),
        )
        UserProfile.objects.get_or_create(user=user, defaults={'role': role})
        self.stdout.write(self.style.SUCCESS(f"  ✓ {role.capitalize()}: {username}"))

    def _create_sample_issues(self):
        """Create sample issue records for demonstration purposes."""
        try:
            student = User.objects.get(username='student1')
            today = timezone.now().date()

            books = Book.objects.all()[:3]
            if books.count() < 2:
                return

            # Active issue (current)
            book1 = books[0]
            if not IssueRecord.objects.filter(student=student, book=book1, status='issued').exists():
                issue1 = IssueRecord.objects.create(
                    student=student,
                    book=book1,
                    issue_date=today - timedelta(days=3),
                    due_date=today + timedelta(days=4),
                    status='issued',
                )
                book1.available_copies = max(0, book1.available_copies - 1)
                book1.save()
                self.stdout.write(self.style.SUCCESS(f"  ✓ Sample issue: student1 → {book1.title}"))

            # Returned issue with fine
            book2 = books[1]
            if not IssueRecord.objects.filter(student=student, book=book2, status='returned').exists():
                old_issue_date = today - timedelta(days=20)
                old_due_date = old_issue_date + timedelta(days=7)
                return_date = today - timedelta(days=5)
                fine = IssueRecord.calculate_fine(old_due_date, return_date)
                IssueRecord.objects.create(
                    student=student,
                    book=book2,
                    issue_date=old_issue_date,
                    due_date=old_due_date,
                    return_date=return_date,
                    fine=fine,
                    status='returned',
                )
                self.stdout.write(self.style.SUCCESS(f"  ✓ Sample return: student1 → {book2.title} (fine: ₹{fine})"))

        except User.DoesNotExist:
            pass
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"  ! Could not create sample issues: {e}"))
