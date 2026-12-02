from django import forms
from .models import Registration

class RegistrationForm(forms.Form):
    attendee_name = forms.CharField(max_length=180)
    attendee_email = forms.EmailField()

class NoteForm(forms.Form):
    note = forms.CharField(widget=forms.Textarea(attrs={'rows':2}), max_length=2000)

class SearchForm(forms.Form):
    q = forms.CharField(required=False)
    event = forms.IntegerField(required=False)
    session = forms.IntegerField(required=False)
    status = forms.ChoiceField(required=False, choices=[('', 'All statuses'), *Registration.Status.choices])
    sort = forms.ChoiceField(required=False, choices=[('reserved','Reserved time'),('status','Status'),('session','Session')])
