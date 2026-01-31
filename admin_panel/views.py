from django.shortcuts import render,redirect,get_object_or_404
from booking.models import InventoryItem, Service, User, Appointment, Staff as BookingStaff, Cancellation
from .models import Staff
from django.shortcuts import render
from django.utils.timezone import now
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator

@login_required(login_url='/login/')
def admin_dashboard(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')


    today = now().date()

    context = {
        # Stats
        "today_appointments": Appointment.objects.filter(
            appointment_date=today
        ).count(),

        "pending_appointments": Appointment.objects.filter(
            status="pending"
        ).count(),

        "total_services": Service.objects.filter(
            is_active=True
        ).count(),

        "total_customers": User.objects.filter(
            role="customer",
            is_active=True
        ).count(),

        # Recent appointments
        "recent_appointments": Appointment.objects.select_related('staff').prefetch_related('services').order_by("-created_at")[:5],
          
        # Popular services
        "popular_services": Service.objects.filter(
            is_active=True
        )[:5],

        # Low stock items
        "low_stock_items": InventoryItem.objects.filter(
            status=InventoryItem.StockStatus.LOW_STOCK
        )[:5],
    }

    return render(request, "salon_admin/dashboard.html", context)

@login_required(login_url='/login/')
def admin_inventory(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')

    items = InventoryItem.objects.filter(is_active=True).select_related('category')

    context = {
        'items': items,
        'total_products': items.count(),
        'in_stock': items.filter(status=InventoryItem.StockStatus.IN_STOCK).count(),
        'low_stock': items.filter(status=InventoryItem.StockStatus.LOW_STOCK).count(),
        'out_of_stock': items.filter(status=InventoryItem.StockStatus.OUT_OF_STOCK).count(),
    }

    return render(request, 'salon_admin/inventory.html', context)
    

@login_required(login_url='/login/')
def admin_appointments(request):
    if request.method == "POST":
        appointment_id = request.POST.get("appointment_id")
        new_status = request.POST.get("status")
        try:
            appointment = Appointment.objects.get(id=appointment_id)
            appointment.status = new_status
            appointment.save()
            messages.success(request, f"Appointment status updated to {new_status}.")
        except Appointment.DoesNotExist:
            messages.error(request, "Appointment not found.")
        return redirect('admin_panel:adminpanel-appointments')

    status_filter = request.GET.get('status')
    search_query = request.GET.get('search', '')

    # Base queryset
    appointments = Appointment.objects.select_related('staff').prefetch_related('services').all()

    # Apply filters
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    
    if search_query:
        appointments = appointments.filter(
            name__icontains=search_query
        ) | appointments.filter(
            email__icontains=search_query
        ) | appointments.filter(
            phone__icontains=search_query
        )

    # Order by most recent first
    appointments = appointments.order_by('-created_at')

    context = {
        'appointments': appointments,
        'status_filter': status_filter,
        'search_query': search_query
    }
    return render(request, 'salon_admin/admin_appointment.html', context) 

@login_required(login_url='/login/')
def admin_availableslots(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')

    from booking.models import AvailableSlot, Staff as BookingStaff
    from datetime import datetime, timedelta
    
    # Get slots with staff info
    slots = AvailableSlot.objects.select_related('staff', 'staff__user').all().order_by('-date', '-start_time')
    
    # Filter by date if provided
    date_filter = request.GET.get('date')
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            slots = slots.filter(date=filter_date)
        except ValueError:
            pass
    
    # Filter by staff if provided
    staff_filter = request.GET.get('staff')
    if staff_filter:
        slots = slots.filter(staff_id=staff_filter)
    
    # Get all staff for filter dropdown
    all_staff = BookingStaff.objects.filter(is_active=True).select_related('user')
    
    context = {
        'slots': slots,
        'all_staff': all_staff,
        'date_filter': date_filter,
        'staff_filter': staff_filter
    }
    
    return render(request, 'salon_admin/availableslots.html', context)

@login_required(login_url='/login/')
def admin_services(request):
    services = Service.objects.all()

    # 🔍 Search
    search = request.GET.get('search')
    if search:
        services = services.filter(name__icontains=search)

    # ✅ Active filter
    is_active = request.GET.get('is_active')
    if is_active == 'yes':
        services = services.filter(is_active=True)
    elif is_active == 'no':
        services = services.filter(is_active=False)

    context = {
        'services': services,
        'search': search,
        'is_active': is_active
    }

    return render(request, 'salon_admin/admin_services.html', context)


@login_required(login_url='/login/')
def admin_staffs(request):
    staffs = Staff.objects.all()

    # 🔍 Search by name, email, or position
    search = request.GET.get('search')
    if search:
        staffs = staffs.filter(
            Q(first_name__icontains=search)
            | Q(last_name__icontains=search)
            | Q(email__icontains=search)
            | Q(position__icontains=search)
        )

    # ✅ Active filter
    is_active = request.GET.get('is_active')
    if is_active == 'yes':
        staffs = staffs.filter(is_active=True)
    elif is_active == 'no':
        staffs = staffs.filter(is_active=False)

    context = {
        'staffs': staffs,
        'search': search,
        'is_active': is_active
    }
    return render(request, 'salon_admin/admin_staffs.html', context)

@login_required(login_url='/login/')
def add_staff(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        position = request.POST.get('position')
        is_active = True if request.POST.get('is_active') == 'on' else False
        
        Staff.objects.create(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            position=position,
            is_active=is_active
        )
        messages.success(request, 'Staff added successfully!')
        return redirect('admin_panel:adminpanel-staffs')
    
    return render(request, 'salon_admin/add_staff.html')

@login_required(login_url='/login/')
def edit_staff(request, staff_id):
    staff = get_object_or_404(Staff, id=staff_id)
    if request.method == 'POST':
        staff.first_name = request.POST.get('first_name')
        staff.last_name = request.POST.get('last_name')
        staff.email = request.POST.get('email')
        staff.phone = request.POST.get('phone')
        staff.position = request.POST.get('position')
        staff.is_active = True if request.POST.get('is_active') == 'on' else False
        staff.save()
        messages.success(request, 'Staff updated successfully!')
        return redirect('admin_panel:adminpanel-staffs')
    
    return render(request, 'salon_admin/edit_staff.html', {'staff': staff})

@login_required(login_url='/login/')
def delete_staff(request, staff_id):
    staff = get_object_or_404(Staff, id=staff_id)
    staff.delete()
    messages.success(request, 'Staff deleted successfully!')
    return redirect('admin_panel:adminpanel-staffs')

@login_required(login_url='/login/')
def admin_customers(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')

    # Get all customers
    customers = User.objects.filter(role='customer').order_by('-created_at')
    
    # Search filter
    search_query = request.GET.get('search', '')
    if search_query:
        customers = customers.filter(
            first_name__icontains=search_query
        ) | customers.filter(
            last_name__icontains=search_query
        ) | customers.filter(
            email__icontains=search_query
        ) | customers.filter(
            phone__icontains=search_query
        )
    
    # Status filter
    status_filter = request.GET.get('status')
    if status_filter == 'active':
        customers = customers.filter(is_active=True)
    elif status_filter == 'inactive':
        customers = customers.filter(is_active=False)
    
    # Get appointment counts for each customer
    from booking.models import Appointment
    for customer in customers:
        customer.appointment_count = Appointment.objects.filter(email=customer.email).count()
    
    context = {
        'customers': customers,
        'search_query': search_query,
        'status_filter': status_filter
    }
    
    return render(request, 'salon_admin/admin_customers.html', context)

@login_required(login_url='/login/')
def admin_billing(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')

    from booking.models import Appointment, ServiceType
    from django.db.models import Sum, Count, Q
    from datetime import datetime, timedelta
    
    # Get all completed appointments for billing
    appointments = Appointment.objects.filter(status='completed').select_related('staff').prefetch_related('services')
    
    # Calculate total revenue from completed appointments
    total_revenue = 0
    for appointment in appointments:
        for service_type in appointment.services.all():
            total_revenue += service_type.price
    
    # Get today's revenue
    today = datetime.now().date()
    today_appointments = appointments.filter(appointment_date=today)
    today_revenue = 0
    for appointment in today_appointments:
        for service_type in appointment.services.all():
            today_revenue += service_type.price
    
    # Get this month's revenue
    month_start = today.replace(day=1)
    month_appointments = appointments.filter(appointment_date__gte=month_start)
    month_revenue = 0
    for appointment in month_appointments:
        for service_type in appointment.services.all():
            month_revenue += service_type.price
    
    # Get recent billing records (completed appointments) with calculated totals
    recent_bills = appointments.order_by('-appointment_date', '-appointment_time')[:20]
    
    # Calculate total for each bill
    for bill in recent_bills:
        bill.total_amount = sum(service.price for service in bill.services.all())
    
    context = {
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'month_revenue': month_revenue,
        'recent_bills': recent_bills,
        'total_appointments': appointments.count()
    }
    
    return render(request, 'salon_admin/admin_billing.html', context)

@login_required(login_url='/login/')
def admin_settings(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')

    from booking.models import Service, Staff as BookingStaff
    from django.conf import settings
    
    if request.method == 'POST':
        # Handle settings updates here if needed
        messages.success(request, 'Settings updated successfully!')
        return redirect('admin_panel:adminpanel-settings')
    
    # Get system stats
    total_services = Service.objects.count()
    active_services = Service.objects.filter(is_active=True).count()
    total_staff = BookingStaff.objects.filter(is_active=True).count()
    
    context = {
        'total_services': total_services,
        'active_services': active_services,
        'total_staff': total_staff,
    }
    
    return render(request, 'salon_admin/admin_settings.html', context)

@login_required(login_url='/login/')
def admin_cancellations(request):
    """Comprehensive cancellations management view"""
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')

    # Get filters
    reason_filter = request.GET.get('reason')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    search_query = request.GET.get('search', '')
    
    # Base queryset with related data
    cancellations = Cancellation.objects.select_related(
        'user', 'appointment', 'appointment__staff', 'appointment__staff__user'
    ).prefetch_related('appointment__services').all()
    
    # Apply filters
    if reason_filter:
        cancellations = cancellations.filter(reason=reason_filter)
    
    if date_from:
        try:
            from datetime import datetime
            date_from_obj = datetime.strptime(date_from, '%Y-%m-%d').date()
            cancellations = cancellations.filter(cancelled_at__date__gte=date_from_obj)
        except ValueError:
            pass
    
    if date_to:
        try:
            from datetime import datetime
            date_to_obj = datetime.strptime(date_to, '%Y-%m-%d').date()
            cancellations = cancellations.filter(cancelled_at__date__lte=date_to_obj)
        except ValueError:
            pass
    
    if search_query:
        cancellations = cancellations.filter(
            Q(user__email__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(appointment__name__icontains=search_query) |
            Q(appointment__email__icontains=search_query) |
            Q(appointment__phone__icontains=search_query)
        )
    
    # Order by most recent first
    cancellations = cancellations.order_by('-cancelled_at')
    
    # Pagination
    paginator = Paginator(cancellations, 20)  # 20 cancellations per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    total_cancellations = cancellations.count()
    today_cancellations = cancellations.filter(
        cancelled_at__date=now().date()
    ).count()
    
    # Reason statistics
    reason_stats = {}
    for reason, label in Cancellation.REASON_CHOICES:
        count = cancellations.filter(reason=reason).count()
        if count > 0:
            reason_stats[reason] = {
                'label': label,
                'count': count,
                'percentage': round((count / total_cancellations) * 100, 1) if total_cancellations > 0 else 0
            }
    
    context = {
        'page_obj': page_obj,
        'cancellations': page_obj,
        'total_cancellations': total_cancellations,
        'today_cancellations': today_cancellations,
        'reason_stats': reason_stats,
        'reason_choices': Cancellation.REASON_CHOICES,
        'reason_filter': reason_filter,
        'date_from': date_from,
        'date_to': date_to,
        'search_query': search_query
    }
    
    return render(request, 'salon_admin/admin_cancellations.html', context)