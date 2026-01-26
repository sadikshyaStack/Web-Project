from django.shortcuts import render,redirect,get_object_or_404
from booking.models import InventoryItem, Service,User
from .models import Staff
from django.shortcuts import render
from django.utils.timezone import now
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Appointments


@login_required(login_url='/login/')
def admin_dashboard(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, "Only Admins or staff are authorized to access this page.")
        return redirect('/login')


    today = now().date()

    context = {
        # Stats
        "today_appointments": Appointments.objects.filter(
            appointment_date=today
        ).count(),

        "pending_appointments": Appointments.objects.filter(
            status="pending"
        ).count(),

        "total_services": Service.objects.filter(
            is_active=True
        ).count(),

        "total_customers": User.objects.filter(
            role="customer",
            is_active=True
        ).count(),

        # Recent appointments (NO customer here)
        "recent_appointments": Appointments.objects.all().order_by("-created_at")[:5],
          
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
            appointment = Appointments.objects.get(id=appointment_id)
            appointment.status = new_status
            appointment.save()
        except Appointments.DoesNotExist:
            messages.error(request, "Appointment not found.")
        return redirect('admin_panel:appointments')

    status_filter = request.GET.get('status')

    if status_filter:
        appointments = Appointments.objects.filter(status=status_filter)
    else:
        appointments = Appointments.objects.all()
    context={
        'appointments':appointments,
        'status_filter':status_filter
    }
    return render(request, 'salon_admin/admin_appointment.html',context) 

@login_required(login_url='/login/')
def admin_availableslots(request):
    return render(request, 'salon_admin/availableslots.html')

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
            first_name__icontains=search
        ) | staffs.filter(
            last_name__icontains=search
        ) | staffs.filter(
            email__icontains=search
        ) | staffs.filter(
            position__icontains=search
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
        return redirect('admin_panel:admin-staffs')
    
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
        return redirect('admin_panel:admin-staffs')
    
    return render(request, 'salon_admin/edit_staff.html', {'staff': staff})

@login_required(login_url='/login/')
def delete_staff(request, staff_id):
    staff = get_object_or_404(Staff, id=staff_id)
    staff.delete()
    messages.success(request, 'Staff deleted successfully!')
    return redirect('admin_panel:admin-staffs')

@login_required(login_url='/login/')
def admin_customers(request):
    return render(request, 'admin/customers.html')

@login_required(login_url='/login/')
def admin_billing(request):
    return render(request, 'admin/billing.html')

@login_required(login_url='/login/')
def admin_settings(request):
    return render(request, 'admin/settings.html')