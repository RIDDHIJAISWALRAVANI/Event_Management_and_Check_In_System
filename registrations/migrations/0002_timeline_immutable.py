from django.db import migrations

CREATE = '''
CREATE OR REPLACE FUNCTION prevent_timeline_change() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'Timeline entries are immutable';
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER timeline_immutable BEFORE UPDATE OR DELETE ON registrations_timelineentry
FOR EACH ROW EXECUTE FUNCTION prevent_timeline_change();
'''
DROP = '''DROP TRIGGER IF EXISTS timeline_immutable ON registrations_timelineentry;
DROP FUNCTION IF EXISTS prevent_timeline_change();'''

def forward(apps, schema_editor):
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute(CREATE)
def reverse(apps, schema_editor):
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute(DROP)

class Migration(migrations.Migration):
    dependencies = [('registrations','0001_initial')]
    operations = [migrations.RunPython(forward, reverse)]
