#!/usr/bin/env python
import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon_project.settings')
django.setup()

from booking.models import User

print("=" * 50)
print("🔍 CHECKING ADMIN USER STATUS")
print("=" * 50)

try:
    admin = User.objects.filter(username='admin').first()
    
    if admin:
        print(f"✅ Admin user found!")
        print(f"👤 Username: {admin.username}")
        print(f"📧 Email: {admin.email}")
        print(f"🔑 Is Staff: {admin.is_staff}")
        print(f"👑 Is Superuser: {admin.is_superuser}")
        print(f"✅ Is Active: {admin.is_active}")
        
        # Test password
        print(f"\n🔐 Testing password...")
        if admin.check_password('admin123'):
            print("✅ Password 'admin123' is CORRECT")
        else:
            print("❌ Password 'admin123' is INCORRECT")
            
    else:
        print("❌ Admin user NOT found!")
        print("Creating admin user...")
        
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@glamourtouchnepal.com',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print("✅ Admin user created successfully!")
        
except Exception as e:
    print(f"❌ Error: {str(e)}")

print("\n" + "=" * 50)
print("🚀 LOGIN INFO:")
print("URL: http://127.0.0.1:8000/login/")
print("Username: admin")
print("Password: admin123")
print("=" * 50)
