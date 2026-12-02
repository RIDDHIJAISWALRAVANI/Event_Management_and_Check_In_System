from django.db import migrations

def forward(apps, schema_editor):
    if schema_editor.connection.vendor == 'sqlite':
        schema_editor.execute("CREATE TRIGGER timeline_no_update BEFORE UPDATE ON registrations_timelineentry BEGIN SELECT RAISE(ABORT, 'Timeline entries are immutable'); END")
        schema_editor.execute("CREATE TRIGGER timeline_no_delete BEFORE DELETE ON registrations_timelineentry BEGIN SELECT RAISE(ABORT, 'Timeline entries are immutable'); END")

def reverse(apps, schema_editor):
    if schema_editor.connection.vendor == 'sqlite':
        schema_editor.execute('DROP TRIGGER IF EXISTS timeline_no_update')
        schema_editor.execute('DROP TRIGGER IF EXISTS timeline_no_delete')

class Migration(migrations.Migration):
    dependencies = [('registrations','0002_timeline_immutable')]
    operations = [migrations.RunPython(forward, reverse)]
