from .models import CapacityAlert

def update_fill_state(session, was_full):
    now_full = session.occupied_count == session.capacity
    if now_full and not was_full:
        session.fill_cycle += 1
        session.save(update_fields=['fill_cycle'])
        CapacityAlert.objects.create(session=session, cycle=session.fill_cycle)
