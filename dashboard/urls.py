
from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('lead/<int:lead_id>/update/', views.update_lead, name='update_lead'),

    # Employee Call History
    path('staff/call-history/', views.employee_call_history, name='employee_call_history'),

    # Employee Follow-ups
    path('staff/followups/', views.employee_followups, name='employee_followups'),
    path('staff/followups/add/', views.add_followup, name='add_followup'),

    path(
        'staff/followups/<int:followup_id>/complete/',
        views.complete_followup,
        name='complete_followup'
    ),

    # Admin All Follow-ups
    path(
        'all-followups/',
        views.admin_followups,
        name='admin_followups'
    ),
    # Admin Call History
    path(
        'all-call-history/',
        views.admin_call_history,
        name='admin_call_history'
    ),
    # Employee Performance Report
    path(
        'employee-performance/',
        views.employee_performance,
        name='employee_performance'
    ),
    path(
    'customer/<int:customer_id>/upload-document/',
    views.upload_document,
    name='upload_document'
    ),

    path(
    'all-documents/',
    views.admin_documents,
    name='admin_documents'
    ),
    path(
    'document/<int:document_id>/view/',
    views.view_document,
    name='view_document'
    ),
    path('customers/', views.customer_list, name='customer_list'),
    path('leads/', views.lead_list, name='lead_list'),
    path('customers/add/', views.add_customer, name='add_customer'),
    path('leads/add/', views.add_lead, name='add_lead'),
    path(
    'document/<int:document_id>/verify/',
    views.verify_document,
    name='verify_document'
    ),
        # Bank Management
    path('banks/', views.bank_list, name='bank_list'),
    path('banks/add/', views.add_bank, name='add_bank'),
    # Loan Scheme Management
    path('loan-schemes/', views.loan_scheme_list, name='loan_scheme_list'),
    path('loan-schemes/add/', views.add_loan_scheme, name='add_loan_scheme'),
    # Loan Application Management
    path('loan-applications/', views.loan_application_list, name='loan_application_list'),
    path('loan-applications/add/', views.add_loan_application, name='add_loan_application'),
    path(
    'loan-applications/<int:application_id>/update/',
    views.update_loan_application,
    name='update_loan_application'
    ),

    path(
    'staff/loan-applications/',
    views.staff_loan_applications,
    name='staff_loan_applications'
    ),
    path(
    'leads/bulk-upload/',
    views.bulk_upload_leads,
    name='bulk_upload_leads'
    ),
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/add/', views.add_employee, name='add_employee'),
    path('leads/distribute/', views.distribute_leads, name='distribute_leads'),
    path(
    'mobile-admin/',
    views.mobile_admin_dashboard,
    name='mobile_admin_dashboard'
    ),
    path('reports/', views.admin_reports, name='admin_reports'),
]
