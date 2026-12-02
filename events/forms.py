from django import forms
from django.core.exceptions import ValidationError
from accounts.models import User
from .models import Event, Session

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['name','description','start_date','end_date','venue']
        widgets = {'start_date':forms.DateInput(attrs={'type':'date'}), 'end_date':forms.DateInput(attrs={'type':'date'})}

class SessionForm(forms.ModelForm):
    starts_at = forms.SplitDateTimeField(widget=forms.SplitDateTimeWidget(date_attrs={'type':'date'}, time_attrs={'type':'time'}))
    class Meta:
        model = Session
        fields = ['title','starts_at','duration_minutes','location','capacity']
    def clean_capacity(self):
        value = self.cleaned_data['capacity']
        if self.instance.pk and value < self.instance.occupied_count:
            raise ValidationError('Capacity cannot be lower than occupied seats.')
        return value

class AssignmentForm(forms.Form):
    user = forms.ModelChoiceField(queryset=User.objects.filter(role=User.Role.STAFF, is_active=True), label='Check-in staff')
