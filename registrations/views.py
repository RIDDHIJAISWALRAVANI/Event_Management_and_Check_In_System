from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.permissions import require_organizer, require_session_access
from events.models import Session
from events.selectors import visible_sessions
from .csv_io import export_attendees, import_attendees
from .forms import NoteForm, RegistrationForm, SearchForm
from .models import Registration
from .queries import filtered_registrations
from .services import add_note, change_status, expire_due, expire_session, reserve

@login_required
def registration_list(request):
    expire_due()
    form = SearchForm(request.GET)
    params = form.cleaned_data if form.is_valid() else {}
    page = Paginator(filtered_registrations(request.user, params), 20).get_page(request.GET.get('page'))
    sessions = visible_sessions(request.user)
    return render(request, 'registrations/list.html', {'form':form,'page':page,'sessions':sessions,'events':{s.event for s in sessions}})

@login_required
def registration_detail(request, pk):
    expire_due()
    reg = get_object_or_404(Registration.objects.select_related('session'), pk=pk)
    require_session_access(request.user, reg.session)
    return render(request, 'registrations/detail.html', {'reg':reg,'timeline':reg.timeline.select_related('actor'),'note_form':NoteForm()})

@login_required
def registration_new(request, session_pk):
    session = get_object_or_404(Session, pk=session_pk, deleted=False)
    require_session_access(request.user, session)
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            reg = reserve(session.pk, form.cleaned_data['attendee_name'], form.cleaned_data['attendee_email'], request.user)
            return redirect('registration_detail', pk=reg.pk)
        except ValidationError as exc:
            form.add_error(None, exc)
    return render(request, 'registrations/form.html', {'form':form,'session':session})

@login_required
@require_POST
def registration_transition(request, pk):
    try:
        change_status(pk, request.POST.get('status'), request.user)
    except ValidationError as exc:
        reg = get_object_or_404(Registration, pk=pk)
        require_session_access(request.user, reg.session)
        return render(request, 'registrations/detail.html', {'reg':reg,'timeline':reg.timeline.select_related('actor'),'note_form':NoteForm(),'error':'; '.join(exc.messages)}, status=400)
    return redirect('registration_detail', pk=pk)

@login_required
@require_POST
def registration_note(request, pk):
    form = NoteForm(request.POST)
    if form.is_valid():
        reg = get_object_or_404(Registration, pk=pk)
        require_session_access(request.user, reg.session)
        add_note(pk, form.cleaned_data['note'], request.user)
    return redirect('registration_detail', pk=pk)

@login_required
def csv_import(request, session_pk):
    require_organizer(request.user)
    session = get_object_or_404(Session, pk=session_pk, deleted=False)
    if request.method == 'POST':
        upload = request.FILES.get('file')
        if not upload:
            error = 'Choose a CSV file.'
        else:
            try:
                report = import_attendees(upload, session, request.user)
                return render(request, 'registrations/import_report.html', {'session':session,'report':report})
            except ValidationError as exc:
                error = '; '.join(exc.messages)
        return render(request, 'registrations/import.html', {'session':session,'error':error}, status=400)
    return render(request, 'registrations/import.html', {'session':session})

@login_required
def csv_export(request, session_pk):
    session = get_object_or_404(Session, pk=session_pk, deleted=False)
    require_session_access(request.user, session)
    expire_session(session.pk)
    return export_attendees(session)
