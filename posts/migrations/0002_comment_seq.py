from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('posts', '0001_initial'),
    ]
    operations = [
        migrations.AddField(
            model_name='comment',
            name='seq',
            field=models.PositiveIntegerField(null=True, blank=True),
        ),
    ]
