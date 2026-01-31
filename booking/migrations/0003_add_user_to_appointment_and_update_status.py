# Generated migration for adding user to appointment and updating status

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('booking', '0002_inventorycategory_inventoryitem'),
    ]

    operations = [
        # Add user field to Appointment
        migrations.AddField(
            model_name='appointment',
            name='user',
            field=models.ForeignKey(
                blank=True,
                help_text='User who booked this appointment',
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='user_appointments',
                to='booking.user'
            ),
        ),
        
        # Update status choices and default
        migrations.AlterField(
            model_name='appointment',
            name='status',
            field=models.CharField(
                choices=[
                    ('booked', 'Booked'),
                    ('confirmed', 'Confirmed'),
                    ('completed', 'Completed'),
                    ('cancelled', 'Cancelled')
                ],
                default='booked',
                max_length=20
            ),
        ),
    ]
