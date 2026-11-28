"""
Library URL Configuration – Campus Library Desk
Maps all URL patterns to their corresponding views.
"""

from django.urls import path
from . import views

urlpatterns = [
    # --- Authentication ---
    path('', views.home_redirect, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # --- Dashboards ---
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/librarian/', views.librarian_dashboard, name='librarian_dashboard'),

    # --- Book Catalogue ---
    path('catalogue/', views.catalogue, name='catalogue'),
    path('catalogue/add/', views.add_book, name='add_book'),
    path('catalogue/edit/<int:book_pk>/', views.edit_book, name='edit_book'),
    path('catalogue/delete/<int:book_pk>/', views.delete_book, name='delete_book'),

    # --- Issue & Return ---
    path('issue/<int:book_pk>/', views.issue_book, name='issue_book'),
    path('return/<int:issue_pk>/', views.return_book, name='return_book'),

    # --- Student Management (Librarian Only) ---
    path('students/register/', views.register_student, name='register_student'),

    # --- About ---
    path('about/', views.about, name='about'),
]
