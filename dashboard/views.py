
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from django.contrib.auth.models import User
from crm.models import Customer, Lead, FollowUp, CallLog, Document
from accounts.models import EmployeeProfile
from django.shortcuts import get_object_or_404
from django.http import FileResponse
import os
import csv
import io
from loans.models import Bank, LoanScheme, LoanApplication
from django.db.models import Count



@login_required
def admin_dashboard(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'ADMIN' if request.user.is_superuser else 'STAFF'}
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    context = {
        'total_customers': Customer.objects.count(),
        'total_leads': Lead.objects.count(),
        'total_employees': User.objects.filter(
            is_superuser=False
        ).count(),
        'interested_leads': Lead.objects.filter(
            status='INTERESTED'
        ).count(),
        'pending_followups': FollowUp.objects.filter(
            completed=False
        ).count(),

        # Total Uploaded Documents
        'total_documents': Document.objects.count(),
    }

    return render(request, 'dashboard/admin_dashboard.html', context)



@login_required
def customer_list(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    customers = Customer.objects.all().order_by('-created_at')

    return render(
        request,
        'dashboard/customer_list.html',
        {'customers': customers}
    )



@login_required
def add_customer(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        address = request.POST.get('address', '').strip()

        if not name or not phone:
            return render(request, 'dashboard/add_customer.html', {
                'error': 'Name and phone are required.',
            })

        if Customer.objects.filter(phone=phone).exists():
            return render(request, 'dashboard/add_customer.html', {
                'error': 'This phone number already exists.',
            })

        Customer.objects.create(
            name=name,
            phone=phone,
            email=email,
            address=address
        )

        return redirect('customer_list')

    return render(request, 'dashboard/add_customer.html')


@login_required
def lead_list(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    leads = Lead.objects.select_related(
        'customer', 'assigned_to'
    ).all().order_by('-created_at')

    return render(
        request,
        'dashboard/lead_list.html',
        {'leads': leads}
    )



@login_required
def add_lead(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    customers = Customer.objects.all().order_by('name')
    employees = User.objects.filter(
        is_superuser=False
    ).order_by('username')

    if request.method == 'POST':
        customer_id = request.POST.get('customer')
        assigned_to_id = request.POST.get('assigned_to')
        status = request.POST.get('status', 'NEW')
        remarks = request.POST.get('remarks', '').strip()

        customer = get_object_or_404(Customer, id=customer_id)

        assigned_to = None
        if assigned_to_id:
            assigned_to = get_object_or_404(
                User,
                id=assigned_to_id,
                is_superuser=False
            )

        if status not in dict(Lead.STATUS_CHOICES):
            return render(request, 'dashboard/add_lead.html', {
                'customers': customers,
                'employees': employees,
                'error': 'Please select a valid lead status.'
            })

        Lead.objects.create(
            customer=customer,
            assigned_to=assigned_to,
            status=status,
            remarks=remarks
        )

        return redirect('lead_list')

    return render(request, 'dashboard/add_lead.html', {
        'customers': customers,
        'employees': employees,
        'status_choices': Lead.STATUS_CHOICES
    })




@login_required
def staff_dashboard(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'STAFF'}
    )

    if profile.role == 'ADMIN':
        return redirect('admin_dashboard')

    today = timezone.localdate()

    assigned_leads = Lead.objects.filter(
        assigned_to=request.user
    ).select_related('customer')

    calls_today = CallLog.objects.filter(
        employee=request.user,
        called_at__date=today
    ).count()

    context = {
        'assigned_leads': assigned_leads,
        'total_leads': assigned_leads.count(),
        'calls_today': calls_today,
        'daily_target': profile.daily_target,
        'remaining_calls': max(profile.daily_target - calls_today, 0),
        'today': today,
    }

    return render(
        request,
        'dashboard/staff_dashboard.html',
        context
    )


def login_view(request):

    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('staff_dashboard')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if user.is_superuser:
                return redirect('admin_dashboard')

            profile, created = EmployeeProfile.objects.get_or_create(
                user=user,
                defaults={'role': 'STAFF'}
            )

            if profile.role == 'ADMIN':
                return redirect('admin_dashboard')

            return redirect('staff_dashboard')

        return render(request, 'dashboard/login.html', {
            'error': 'Invalid username or password'
        })

    return render(request, 'dashboard/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')





@login_required
def update_lead(request, lead_id):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    profile = get_object_or_404(
        EmployeeProfile,
        user=request.user
    )

    if profile.role != 'STAFF':
        return redirect('admin_dashboard')

    lead = get_object_or_404(
        Lead,
        id=lead_id,
        assigned_to=request.user
    )

    if request.method == 'POST':

        new_status = request.POST.get('status')
        remarks = request.POST.get('remarks', '').strip()

        valid_statuses = [
            'NEW',
            'CONTACTED',
            'INTERESTED',
            'NOT_INTERESTED',
            'FOLLOW_UP',
            'CONVERTED',
        ]

        if new_status not in valid_statuses:
            return render(request, 'dashboard/lead_update.html', {
                'lead': lead,
                'error': 'Please select a valid status.'
            })

        lead.status = new_status
        lead.remarks = remarks
        lead.save()

        CallLog.objects.create(
            lead=lead,
            employee=request.user,
            call_status=new_status,
            remarks=remarks
        )

        return redirect('staff_dashboard')

    return render(request, 'dashboard/lead_update.html', {
        'lead': lead
    })



@login_required
def employee_call_history(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'STAFF'}
    )

    if profile.role != 'STAFF':
        return redirect('admin_dashboard')

    call_logs = CallLog.objects.filter(
        employee=request.user
    ).select_related(
        'lead',
        'lead__customer'
    ).order_by('-called_at')

    context = {
        'call_logs': call_logs,
    }

    return render(
        request,
        'dashboard/call_history.html',
        context
    )





@login_required
def employee_followups(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'STAFF'}
    )

    if profile.role != 'STAFF':
        return redirect('admin_dashboard')

    followups = FollowUp.objects.filter(
        assigned_to=request.user
    ).select_related(
        'lead',
        'lead__customer'
    ).order_by('scheduled_at')

    context = {
        'followups': followups,
    }

    return render(
        request,
        'dashboard/followups.html',
        context
    )




@login_required
def add_followup(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'STAFF'}
    )

    if profile.role != 'STAFF':
        return redirect('admin_dashboard')

    assigned_leads = Lead.objects.filter(
        assigned_to=request.user
    )

    if request.method == 'POST':

        lead_id = request.POST.get('lead')
        scheduled_at = request.POST.get('scheduled_at')
        notes = request.POST.get('notes', '').strip()

        lead = get_object_or_404(
            Lead,
            id=lead_id,
            assigned_to=request.user
        )

        if not scheduled_at:
            return render(request, 'dashboard/add_followup.html', {
                'assigned_leads': assigned_leads,
                'error': 'Please select follow-up date and time.'
            })

        FollowUp.objects.create(
            lead=lead,
            assigned_to=request.user,
            scheduled_at=scheduled_at,
            notes=notes
        )

        return redirect('employee_followups')

    return render(request, 'dashboard/add_followup.html', {
        'assigned_leads': assigned_leads
    })






@login_required
def complete_followup(request, followup_id):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'STAFF'}
    )

    if profile.role != 'STAFF':
        return redirect('admin_dashboard')

    followup = get_object_or_404(
        FollowUp,
        id=followup_id,
        assigned_to=request.user
    )

    if request.method == 'POST':
        followup.completed = True
        followup.save(update_fields=['completed'])

    return redirect('employee_followups')





@login_required
def admin_followups(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    followups = FollowUp.objects.select_related(
        'lead',
        'lead__customer',
        'assigned_to'
    ).order_by('scheduled_at')

    context = {
        'followups': followups,
    }

    return render(
        request,
        'dashboard/admin_followups.html',
        context
    )



@login_required
def admin_call_history(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    call_logs = CallLog.objects.select_related(
        'lead',
        'lead__customer',
        'employee'
    ).order_by('-called_at')

    context = {
        'call_logs': call_logs,
    }

    return render(
        request,
        'dashboard/admin_call_history.html',
        context
    )




@login_required
def employee_performance(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    employees = User.objects.filter(
        is_superuser=False
    ).order_by('username')

    performance_data = []

    for employee in employees:

        assigned_leads = Lead.objects.filter(
            assigned_to=employee
        ).count()

        total_calls = CallLog.objects.filter(
            employee=employee
        ).count()

        completed_followups = FollowUp.objects.filter(
            assigned_to=employee,
            completed=True
        ).count()

        pending_followups = FollowUp.objects.filter(
            assigned_to=employee,
            completed=False
        ).count()

        performance_data.append({
            'employee': employee,
            'assigned_leads': assigned_leads,
            'total_calls': total_calls,
            'completed_followups': completed_followups,
            'pending_followups': pending_followups,
        })

    return render(
        request,
        'dashboard/employee_performance.html',
        {'performance_data': performance_data}
    )



@login_required
def upload_document(request, customer_id):

    customer = get_object_or_404(Customer, id=customer_id)

    # Admin can upload documents for any customer
    if not request.user.is_superuser:
        profile = get_object_or_404(
            EmployeeProfile,
            user=request.user
        )

        if profile.role == 'STAFF':
            assigned = Lead.objects.filter(
                customer=customer,
                assigned_to=request.user
            ).exists()

            if not assigned:
                return redirect('staff_dashboard')

        elif profile.role != 'ADMIN':
            return redirect('login')

    if request.method == 'POST':

        document_type = request.POST.get('document_type')
        uploaded_file = request.FILES.get('file')

        if not uploaded_file or document_type not in dict(Document.DOCUMENT_TYPES):
            return render(request, 'dashboard/upload_document.html', {
                'customer': customer,
                'error': 'Please select a valid document type and file.'
            })

        # File type validation
        allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
        max_size = 5 * 1024 * 1024  # 5 MB

        file_extension = os.path.splitext(uploaded_file.name)[1].lower()

        if file_extension not in allowed_extensions:
            return render(request, 'dashboard/upload_document.html', {
                'customer': customer,
                'error': 'Only PDF, JPG, JPEG and PNG files are allowed.'
            })

        if uploaded_file.size > max_size:
            return render(request, 'dashboard/upload_document.html', {
                'customer': customer,
                'error': 'File size must be less than 5 MB.'
            })

        Document.objects.create(
            customer=customer,
            document_type=document_type,
            file=uploaded_file
        )

        return redirect('admin_dashboard')

    return render(request, 'dashboard/upload_document.html', {
        'customer': customer
    })




@login_required
def admin_documents(request):

    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    search_query = request.GET.get('search', '').strip()

    documents = Document.objects.select_related(
        'customer'
    ).order_by('-uploaded_at')

    if search_query:
        documents = documents.filter(
            customer__name__icontains=search_query
        )

    return render(
        request,
        'dashboard/admin_documents.html',
        {
            'documents': documents,
            'search_query': search_query,
        }
    )




@login_required
def view_document(request, document_id):

    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    document = get_object_or_404(
        Document,
        id=document_id
    )

    return FileResponse(
        document.file.open('rb'),
        as_attachment=False,
        filename=document.file.name.split('/')[-1]
    )


@login_required
def verify_document(request, document_id):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    document = get_object_or_404(Document, id=document_id)

    if request.method == 'POST':
        status = request.POST.get('status')
        remarks = request.POST.get('verification_remarks', '').strip()

        if status not in ['APPROVED', 'REJECTED']:
            return redirect('admin_documents')

        document.verification_status = status
        document.verification_remarks = remarks
        document.verified_at = timezone.now()
        document.save()

    return redirect('admin_documents')



from loans.models import Bank


@login_required
def bank_list(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    banks = Bank.objects.all().order_by('bank_name')

    return render(request, 'dashboard/bank_list.html', {
        'banks': banks
    })


@login_required
def add_bank(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    if request.method == 'POST':
        bank_name = request.POST.get('bank_name', '').strip()
        branch = request.POST.get('branch', '').strip()
        contact_number = request.POST.get('contact_number', '').strip()
        email = request.POST.get('email', '').strip()

        if bank_name:
            Bank.objects.create(
                bank_name=bank_name,
                branch=branch,
                contact_number=contact_number,
                email=email
            )
            return redirect('bank_list')

    return render(request, 'dashboard/add_bank.html')



@login_required
def loan_scheme_list(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    schemes = LoanScheme.objects.select_related('bank').all()

    return render(request, 'dashboard/loan_scheme_list.html', {
        'schemes': schemes
    })


@login_required
def add_loan_scheme(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    banks = Bank.objects.all()

    if request.method == 'POST':
        bank_id = request.POST.get('bank')
        scheme_name = request.POST.get('scheme_name', '').strip()
        loan_type = request.POST.get('loan_type')
        interest_rate = request.POST.get('interest_rate')
        minimum_amount = request.POST.get('minimum_amount')
        maximum_amount = request.POST.get('maximum_amount')

        bank = get_object_or_404(Bank, id=bank_id)

        if (
            scheme_name and
            loan_type and
            interest_rate and
            minimum_amount and
            maximum_amount
        ):
            LoanScheme.objects.create(
                bank=bank,
                scheme_name=scheme_name,
                loan_type=loan_type,
                interest_rate=interest_rate,
                minimum_amount=minimum_amount,
                maximum_amount=maximum_amount
            )
            return redirect('loan_scheme_list')

    return render(request, 'dashboard/add_loan_scheme.html', {
        'banks': banks
    })


@login_required
def loan_application_list(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    applications = LoanApplication.objects.select_related(
        'customer', 'bank', 'scheme'
    ).all().order_by('-applied_date')

    return render(request, 'dashboard/loan_application_list.html', {
        'applications': applications,
        'status_choices': LoanApplication.STATUS_CHOICES
    })

@login_required
def add_loan_application(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    customers = Customer.objects.all()
    schemes = LoanScheme.objects.select_related('bank').all()

    if request.method == 'POST':
        customer_id = request.POST.get('customer')
        scheme_id = request.POST.get('scheme')
        loan_amount = request.POST.get('loan_amount')
        remarks = request.POST.get('remarks', '').strip()

        customer = get_object_or_404(Customer, id=customer_id)
        scheme = get_object_or_404(LoanScheme, id=scheme_id)

        if loan_amount:
            try:
                amount = float(loan_amount)

                if scheme.minimum_amount <= amount <= scheme.maximum_amount:
                    LoanApplication.objects.create(
                        customer=customer,
                        bank=scheme.bank,
                        scheme=scheme,
                        loan_amount=amount,
                        remarks=remarks
                    )
                    return redirect('loan_application_list')

            except ValueError:
                pass

    return render(request, 'dashboard/add_loan_application.html', {
        'customers': customers,
        'schemes': schemes
    })


@login_required
def update_loan_application(request, application_id):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    application = get_object_or_404(
        LoanApplication,
        id=application_id
    )

    if request.method == 'POST':
        status = request.POST.get('status')
        remarks = request.POST.get('remarks', '').strip()

        valid_statuses = [
            'APPLIED',
            'PROCESSING',
            'APPROVED',
            'REJECTED',
            'DISBURSED',
            'CLOSED'
        ]

        if status in valid_statuses:
            application.status = status
            application.remarks = remarks
            application.save()

    return redirect('loan_application_list')




@login_required
def staff_loan_applications(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    applications = LoanApplication.objects.filter(
        customer__leads__assigned_to=request.user
    ).select_related(
        'customer', 'bank', 'scheme'
    ).distinct().order_by('-applied_date')

    return render(
        request,
        'dashboard/staff_loan_applications.html',
        {'applications': applications}
    )




@login_required
def bulk_upload_leads(request):

    profile, created = EmployeeProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'role': 'ADMIN' if request.user.is_superuser else 'STAFF'
        }
    )

    if not request.user.is_superuser and profile.role != 'ADMIN':
        return redirect('staff_dashboard')

    if request.method == 'POST':
        uploaded_file = request.FILES.get('csv_file')

        if not uploaded_file:
            return render(request, 'dashboard/bulk_upload_leads.html', {
                'error': 'Please select a CSV file.'
            })

        try:
            file_data = uploaded_file.read().decode('utf-8-sig')
            reader = csv.DictReader(io.StringIO(file_data))

            required_columns = {
                'name', 'phone', 'email', 'address',
                'status', 'assigned_to'
            }

            if not reader.fieldnames or not required_columns.issubset(
                set(reader.fieldnames)
            ):
                return render(request, 'dashboard/bulk_upload_leads.html', {
                    'error': 'CSV must contain: name, phone, email, address, status, assigned_to.'
                })

            success_count = 0
            errors = []

            for row_number, row in enumerate(reader, start=2):
                name = (row.get('name') or '').strip()
                phone = (row.get('phone') or '').strip()
                email = (row.get('email') or '').strip()
                address = (row.get('address') or '').strip()
                status = (row.get('status') or 'NEW').strip().upper()
                username = (row.get('assigned_to') or '').strip()

                if not name or not phone:
                    errors.append(f'Row {row_number}: Name and phone are required.')
                    continue

                if status not in dict(Lead.STATUS_CHOICES):
                    errors.append(f'Row {row_number}: Invalid lead status.')
                    continue

                assigned_to = None

                if username:
                    try:
                        assigned_to = User.objects.get(
                            username=username,
                            is_superuser=False
                        )
                    except User.DoesNotExist:
                        errors.append(
                            f'Row {row_number}: Employee {username} not found.'
                        )
                        continue

                customer, created = Customer.objects.get_or_create(
                    phone=phone,
                    defaults={
                        'name': name,
                        'email': email,
                        'address': address
                    }
                )

                Lead.objects.create(
                    customer=customer,
                    assigned_to=assigned_to,
                    status=status
                )

                success_count += 1

            return render(request, 'dashboard/bulk_upload_leads.html', {
                'success_count': success_count,
                'errors': errors
            })

        except (UnicodeDecodeError, csv.Error):
            return render(request, 'dashboard/bulk_upload_leads.html', {
                'error': 'Invalid CSV file. Please upload a valid UTF-8 CSV.'
            })

    return render(request, 'dashboard/bulk_upload_leads.html')




@login_required
def employee_list(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    employees = User.objects.filter(
        is_superuser=False
    ).select_related('employeeprofile').order_by('username')

    return render(request, 'dashboard/employee_list.html', {
        'employees': employees
    })


@login_required
def add_employee(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        phone = request.POST.get('phone', '').strip()
        daily_target = request.POST.get('daily_target', '100')

        if not username or not password:
            return render(request, 'dashboard/add_employee.html', {
                'error': 'Username and password are required.'
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'dashboard/add_employee.html', {
                'error': 'Username already exists.'
            })

        try:
            target = int(daily_target)
            if target <= 0:
                raise ValueError
        except ValueError:
            return render(request, 'dashboard/add_employee.html', {
                'error': 'Enter a valid daily target.'
            })

        employee = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        EmployeeProfile.objects.create(
            user=employee,
            role='STAFF',
            phone=phone,
            daily_target=target
        )

        return redirect('employee_list')

    return render(request, 'dashboard/add_employee.html')




@login_required
def distribute_leads(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    employees = User.objects.filter(
        is_superuser=False
    ).order_by('username')

    leads = Lead.objects.filter(
        assigned_to__isnull=True
    ).select_related('customer').order_by('-created_at')

    if request.method == 'POST':
        employee_id = request.POST.get('employee')
        lead_ids = request.POST.getlist('lead_ids')

        employee = get_object_or_404(
            User,
            id=employee_id,
            is_superuser=False
        )

        if lead_ids:
            Lead.objects.filter(
                id__in=lead_ids,
                assigned_to__isnull=True
            ).update(assigned_to=employee)

            return redirect('distribute_leads')

    return render(request, 'dashboard/distribute_leads.html', {
        'employees': employees,
        'leads': leads
    })



@login_required
def mobile_admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    total_leads = Lead.objects.count()
    total_customers = Customer.objects.count()
    total_employees = User.objects.filter(
        is_superuser=False
    ).count()
    total_applications = LoanApplication.objects.count()

    context = {
        'total_leads': total_leads,
        'total_customers': total_customers,
        'total_employees': total_employees,
        'total_applications': total_applications,
    }

    return render(
        request,
        'dashboard/mobile_admin_dashboard.html',
        context
    )



@login_required
def admin_reports(request):
    if not request.user.is_superuser:
        return redirect('staff_dashboard')

    lead_summary = Lead.objects.values(
        'status'
    ).annotate(
        total=Count('id')
    ).order_by('status')

    loan_summary = LoanApplication.objects.values(
        'status'
    ).annotate(
        total=Count('id')
    ).order_by('status')

    context = {
        'total_leads': Lead.objects.count(),
        'total_customers': Customer.objects.count(),
        'total_employees': User.objects.filter(
            is_superuser=False
        ).count(),
        'total_applications': LoanApplication.objects.count(),
        'lead_summary': lead_summary,
        'loan_summary': loan_summary,
    }

    return render(
        request,
        'dashboard/admin_reports.html',
        context
    )