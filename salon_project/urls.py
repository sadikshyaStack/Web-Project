from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Default admin site
    path('admin/', admin.site.urls),
    
    # Custom dashboard (accessible at /dashboard/)
    # path('dashboard/', home, name='dashboard'),
    
    # Root URL
    path('', include('salon_main_pages.urls')),
    path('', include('booking.urls')),
    path('adminpanel/', include(('admin_panel.urls', 'admin_panel'), namespace='admin_panel')),
    
    # Forgot Password
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='auth/password_reset.html'
        ),
        name='password_reset'
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='auth/password_reset_done.html'
        ),
        name='password_reset_done'
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='auth/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='auth/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

]

# Admin site customizations
admin.site.site_header = 'Salon Management System'
admin.site.site_title = 'Salon Admin'
admin.site.index_title = 'Admin Panel'

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
