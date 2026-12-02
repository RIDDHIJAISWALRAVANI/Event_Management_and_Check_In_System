import csv
import io
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import HttpResponse
from .models import Registration
from .services import reserve

MAX_BYTES = 2_000_000
MAX_ROWS = 5000

def import_attendees(upload, session, actor):
    if upload.size > MAX_BYTES:
        raise ValidationError('CSV exceeds the 2 MB limit.')
    try:
        raw = upload.read().decode('utf-8-sig')
    except UnicodeDecodeError:
        raise ValidationError('CSV must use UTF-8 encoding.')
    try:
        reader = csv.DictReader(io.StringIO(raw, newline=''))
        if not reader.fieldnames or set(reader.fieldnames) != {'name','email'} or len(reader.fieldnames) != 2:
            raise ValidationError('CSV headers must be name,email.')
        report = []
        for number, row in enumerate(reader, start=2):
            if number > MAX_ROWS + 1:
                raise ValidationError('CSV exceeds the 5000-row limit.')
            name, email = (row.get('name') or '').strip(), (row.get('email') or '').strip().lower()
            if not name or len(name) > 180 or not email or len(email) > 254 or None in row:
                report.append((number, email, 'Invalid', 'Missing or malformed name/email columns.'))
                continue
            try:
                validate_email(email)
            except ValidationError:
                report.append((number, email, 'Invalid', 'Invalid email address.'))
                continue
            if Registration.objects.filter(session=session, attendee_email=email).exists():
                report.append((number, email, 'Duplicate', 'Email already registered for this session.'))
                continue
            try:
                reserve(session.pk, name, email, actor)
                report.append((number, email, 'Created', ''))
            except ValidationError as exc:
                report.append((number, email, 'Invalid', '; '.join(exc.messages)))
        return report
    except csv.Error:
        raise ValidationError('Malformed CSV file.')

def export_attendees(session):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="session-{session.pk}-check-in.csv"'
    writer = csv.writer(response)
    writer.writerow(['name','email','status','reserved_at'])
    for reg in session.registrations.order_by('attendee_name').iterator():
        # A leading tab prevents spreadsheet programs treating attendee values as formulas.
        safe = lambda s: "\t" + s if s and s[0] in '=+-@' else s
        writer.writerow([safe(reg.attendee_name), safe(reg.attendee_email), reg.get_status_display(), reg.reserved_at.isoformat()])
    return response
