# Loan CRM – Loan Customer Relationship Management System

## Project Overview
Loan CRM is a web-based Customer Relationship Management system developed using Python and Django. It helps administrators manage customer leads, assign leads to employees, track follow-ups, manage loan applications, and monitor employee performance.

## Technologies Used
- Python
- Django
- SQLite
- HTML
- CSS
- Bootstrap
- JavaScript

## Main Features

### Admin Portal
- Admin dashboard with overall statistics
- Customer and lead management
- Bulk lead upload
- Lead distribution among employees
- Employee management and daily call targets
- Call history and follow-up monitoring
- Document collection and verification
- Bank and loan scheme management
- Loan application tracking and status updates
- Employee performance reports

### Staff Portal
- View assigned leads
- Update lead status and remarks
- Record customer calls
- Schedule and complete follow-ups
- Upload customer documents
- Track loan applications
- View personal call history and performance

### Mobile Admin Interface
- Mobile-friendly admin dashboard
- Separate mobile admin URL
- Responsive navigation and management pages

## Installation and Setup

1. Clone the repository:

   `git clone https://github.com/Aswa-1/Loan-CRM.git`

2. Open the project folder:

   `cd Loan-CRM`

3. Create a virtual environment:

   `python -m venv venv`

4. Activate the virtual environment:

   `venv\Scripts\activate`

5. Install dependencies:

   `pip install -r requirements.txt`

6. Apply migrations:

   `python manage.py migrate`

7. Create an admin account:

   `python manage.py createsuperuser`

8. Run the development server:

   `python manage.py runserver`

9. Open `http://127.0.0.1:8000/` in your browser.

## Project URLs
- Admin Portal: `/`
- Staff Portal: `/staff/`
- Mobile Admin: `/mobile-admin/`

## Developer
Aswa S Lal

GitHub: https://github.com/Aswa-1