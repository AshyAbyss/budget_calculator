from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('calcu', '0002_remove_income_date'),
    ]

    operations = [
        migrations.AddField(
            model_name='income',
            name='owner',
            field=models.ForeignKey(blank=True, null=True, on_delete=models.SET_NULL, to='calcu.user'),
        ),
        migrations.AddField(
            model_name='expenses',
            name='owner',
            field=models.ForeignKey(blank=True, null=True, on_delete=models.SET_NULL, to='calcu.user'),
        ),
    ]
