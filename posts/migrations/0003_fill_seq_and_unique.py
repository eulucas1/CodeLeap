from django.db import migrations, models

def fill_seq(apps, schema_editor):
    Comment = apps.get_model('posts', 'Comment')
    Post = apps.get_model('posts', 'Post')
    for post in Post.objects.all():
        qs = Comment.objects.filter(post=post).order_by('created_datetime', 'id')
        n = 0
        for c in qs:
            n += 1
            c.seq = n
            c.save(update_fields=['seq'])

class Migration(migrations.Migration):
    dependencies = [
        ('posts', '0002_comment_seq'),
    ]
    operations = [
        migrations.RunPython(fill_seq, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='comment',
            name='seq',
            field=models.PositiveIntegerField(),
        ),
        migrations.AlterUniqueTogether(
            name='comment',
            unique_together={('post','seq')},
        ),
    ]
