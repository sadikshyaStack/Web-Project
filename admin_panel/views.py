from django.shortcuts import render
from booking.models import InventoryItem, Service, Appointment, User
from django.shortcuts import render
from django.utils.timezone import now
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.contrib import messages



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

        # Recent appointments (NO customer here)
        "recent_appointments": Appointment.objects.select_related(
            "staff",
        ).order_by("-created_at")[:5],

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
    
@login_required
def admin_appointments(request):
    return render(request, 'admin/appointments.html')

@login_required
def admin_services(request):
    return render(request, 'admin/services.html')

@login_required
def admin_staffs(request):
    return render(request, 'admin/staffs.html')

@login_required
def admin_customers(request):
    return render(request, 'admin/customers.html')

@login_required
def admin_billing(request):
    return render(request, 'admin/billing.html')

@login_required
def admin_settings(request):
    return render(request, 'admin/settings.html')