# Campus Library Desk
### Professional Django Library Management System  
**Alliance University Hackathon & Practical Examination Project**

---

## Overview

**Campus Library Desk** is a full-stack, production-quality Library Management Web Application built with Python and Django. It satisfies all six project requirements:

| # | Requirement | Status |
|---|-------------|--------|
| 1 | Login & Session Management | ✅ Complete |
| 2 | Book Catalogue | ✅ Complete |
| 3 | Issue Books | ✅ Complete |
| 4 | Return Books & Fine Calculation | ✅ Complete |
| 5 | Student & Librarian Dashboards | ✅ Complete |
| 6 | Code Quality & Project Structure | ✅ Complete |

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Django 5 |
| Database | SQLite (Django default) |
| Frontend | HTML5, CSS3, Bootstrap 5 (CDN), Bootstrap Icons |
| Auth | Django built-in auth + custom role model |
| ORM | Django ORM |
| Sessions | Django sessions middleware |

---

## Project Structure

```
CampusLibrary/
│
├── manage.py                      # Django management CLI
│
├── CampusLibrary/                 # Project configuration package
│   ├── __init__.py
│   ├── settings.py                # All project settings incl. lockout config
│   ├── urls.py                    # Root URL dispatcher
│   ├── wsgi.py
│   └── asgi.py
│
├── library/                       # Main application
│   ├── migrations/                # Database migration files
│   ├── management/commands/
│   │   └── seed_data.py           # Demo data seeder
│   ├── __init__.py
│   ├── admin.py                   # Django admin registrations
│   ├── decorators.py              # Role-based access decorators
│   ├── forms.py                   # All Django forms
│   ├── models.py                  # Book, IssueRecord, UserProfile, LoginAttempt
│   ├── urls.py                    # App-level URL patterns
│   └── views.py                   # All view logic (MVT)
│
├── templates/                     # HTML templates
│   ├── base.html                  # Base layout with sidebar + topbar
│   ├── login.html                 # Professional login page
│   ├── student_dashboard.html     # Student portal
│   ├── librarian_dashboard.html   # Librarian portal
│   ├── catalogue.html             # Book catalogue
│   ├── book_form.html             # Add / Edit book form
│   ├── issue_book.html            # Issue confirmation
│   ├── return_book.html           # Return + fine calculation
│   ├── confirm_delete.html        # Delete confirmation
│   ├── registration.html          # Register student
│   └── about.html                 # About page
│
├── static/
│   ├── css/style.css              # Complete design system (900+ lines)
│   └── js/script.js               # Sidebar toggle, date, auto-dismiss
│
└── db.sqlite3                     # SQLite database (auto-created)
```

---

## Quick Start

### 1. Clone / Open in VS Code

Open the `CampusLibrary/` folder in your terminal.

### 2. Install Django

```bash
pip install django
```

### 3. Apply Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Load Demo Data

```bash
python manage.py seed_data
```

This creates:
- **20 sample books**
- Demo student accounts (student1, student2, student3)
- Demo librarian account (librarian1)
- 2 sample issue records for student1

### 5. Run the Server

```bash
python manage.py runserver
```

Open your browser at: **http://127.0.0.1:8000/**

---

## Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| Student | `student1` | `Student@123` |
| Student | `student2` | `Student@123` |
| Student | `student3` | `Student@123` |
| Librarian | `librarian1` | `Librarian@123` |

> **Tip:** The login page has clickable demo credential cards — just click to auto-fill.

---

## Feature Details

### 1. Login & Session Management
- Custom login view using Django's `authenticate()` and `login()`
- **Account lockout** after 3 consecutive failed attempts (configurable in settings.py)
  - `LOGIN_MAX_ATTEMPTS = 3`
  - `LOGIN_LOCKOUT_MINUTES = 5`
- Lockout tracked server-side in `LoginAttempt` model
- Failed-attempt counter resets on successful login
- Password stored using Django's PBKDF2 hashing (never plain text)
- Show/hide password toggle
- Role-based redirect (student → student dashboard, librarian → librarian dashboard)
- CSRF protection on all POST forms
- Logout terminates session cleanly

### 2. Book Catalogue
- Full table of all books with Book ID, Title, Author, Copies, Availability
- Real-time **Available / Not Available** badges
- Search by Book ID, title, or author
- Empty state when no results
- **Librarian**: Add, Edit, Delete books
- **Student**: View and issue only
- Delete blocked if active issues exist

### 3. Issue Books
All 7 rules enforced:
1. ✅ Book must have available copies
2. ✅ Student max 3 active issues
3. ✅ No duplicate active issue (same student + same book)
4. ✅ Due date = issue date + 7 days (auto-calculated)
5. ✅ available_copies decremented by 1 on issue
6. ✅ Students can only issue for themselves
7. ✅ Atomic database transactions prevent race conditions

### 4. Return Books & Fine Calculation
- Students select return date
- Fine calculated **strictly on the backend** (browser value never trusted)
- Formula: `Fine = min(late_days × 2, 50)` in Rs.
- Two-step flow: (1) Calculate & show fine, (2) Confirm return
- available_copies incremented by 1 on return
- Cannot return a book twice
- Return date cannot be before issue date

### 5. Dashboards

**Student Dashboard:**
- Currently Issued, Overdue, Due Soon, Total Fines stats
- Full issue history table with colour-coded rows
- Return action button for active issues

**Librarian Dashboard:**
- 6 stat cards: Total Books, Total Copies, Issued, Available, Students, Overdue
- Full issue record table (all students)
- Search by student name/username or book
- Filter by: All / Issued / Returned / Overdue
- Quick links to Add Book, Register Student, Catalogue

### 6. Code Quality
- Django MVT architecture strictly followed
- Role-based decorators: `@librarian_required`, `@student_required`
- Reusable `base.html` template inheritance
- Comments on all important business logic
- `select_for_update()` atomic transactions for issue/return
- No raw SQL — Django ORM throughout
- Backend validation for all critical inputs
- CSRF tokens on every POST form

---

## URL Map

| URL | View | Access |
|-----|------|--------|
| `/` | Redirect to dashboard | Authenticated |
| `/login/` | Login page | Public |
| `/logout/` | Logout | Authenticated |
| `/dashboard/student/` | Student dashboard | Student only |
| `/dashboard/librarian/` | Librarian dashboard | Librarian only |
| `/catalogue/` | Book catalogue | Authenticated |
| `/catalogue/add/` | Add book | Librarian only |
| `/catalogue/edit/<pk>/` | Edit book | Librarian only |
| `/catalogue/delete/<pk>/` | Delete book | Librarian only |
| `/issue/<pk>/` | Issue book | Student only |
| `/return/<pk>/` | Return book | Student only |
| `/students/register/` | Register student | Librarian only |
| `/about/` | About page | Authenticated |
| `/admin/` | Django admin | Superuser |

---

## Design System

| Token | Value | Usage |
|-------|-------|-------|
| Primary | `#542633` Oxblood | Buttons, sidebar accents, badges |
| Secondary | `#242124` Ink Charcoal | Sidebar background, headings |
| Accent | `#987782` Muted Mauve | Muted text, borders, icons |
| Highlight | `#D7B9BD` Dusty Blush | Hover, light backgrounds |
| Background | `#F7F4F2` Paper White | Page background |
| Card | `#FFFFFF` | Card surfaces |
| Text | `#45383A` Deep Brown | Body text |

Typography: **Playfair Display** (serif) for page titles · **Inter** (sans) for everything else

---

## Testing Checklist

### Login
- [x] Correct credentials → redirected to correct dashboard
- [x] Wrong credentials → error with remaining attempts shown
- [x] 3 failed attempts → account locked with message
- [x] Lockout expires after 5 minutes → login succeeds
- [x] Logout clears session → redirected to login

### Book Catalogue
- [x] All books displayed in table
- [x] Search filters by ID, title, author
- [x] Zero copies → "Not Available" badge (red)
- [x] Available copies → "Available" badge (green)
- [x] Librarian sees Edit / Delete actions
- [x] Student sees Issue button (or Unavailable if 0 copies)

### Issue Book
- [x] Successful issue → available_copies –1, dashboard updated
- [x] No copies → "This book is currently unavailable."
- [x] 3 active issues → "You have reached the maximum limit of 3 issued books."
- [x] Duplicate active issue → "You have already issued this book."
- [x] Due date = issue date + 7 days ✓

### Return Book
- [x] On-time return → ₹0 fine
- [x] 1 day late → ₹2 fine
- [x] 25 days late → ₹50 fine (capped)
- [x] Return → available_copies +1
- [x] Can't return twice
- [x] Return date < issue date → validation error
- [x] Fine calculated on backend only

### Dashboards
- [x] Student sees only own records
- [x] Librarian sees all records
- [x] Student can't access `/dashboard/librarian/`
- [x] Librarian can't access `/dashboard/student/`
- [x] Stats are computed from live database

---

## Django Admin

Create a superuser to access `/admin/`:

```bash
python manage.py createsuperuser
```

Admin panels are registered for: Books, Issue Records, User Profiles, Login Attempts.
# Campus-Library-Bhavaya
