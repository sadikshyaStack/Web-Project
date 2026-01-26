from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("admin_panel", "0003_staff_created_at"),
    ]

    operations = [
        migrations.AddField(
            model_name="staff",
            name="position",
            field=models.CharField(blank=True, default="", max_length=120),
        ),
    ]

