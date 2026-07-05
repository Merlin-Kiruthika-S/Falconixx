"""
utils/scheduler.py
Adaptive study schedule generator for Falconix.
"""

from datetime import date, timedelta


def _calculate_weights(subjects):
    weights = {}
    for s in subjects:
        pct = (s['marks'] / s['total_marks'] * 100) if s['total_marks'] else 0
        weights[s['name']] = max(10, (100 - pct) + 10)
    return weights


def _get_priority_label(pct):
    if pct < 40:  return 'Critical'
    elif pct < 60: return 'High'
    elif pct < 75: return 'Medium'
    else:          return 'Low'


def generate_study_schedule(subjects, available_hours, days_ahead):
    if not subjects:
        return []

    weights       = _calculate_weights(subjects)
    total_weight  = sum(weights.values())
    available_min = available_hours * 60

    schedule = []
    today    = date.today()

    for day_offset in range(days_ahead):
        study_date  = today + timedelta(days=day_offset)
        day_subjects = subjects.copy()
        day_subjects.sort(
            key=lambda s: (s['marks'] / s['total_marks'] if s['total_marks'] else 0)
                          + (day_offset * 0.01 * subjects.index(s))
        )

        for subj in day_subjects:
            weight      = weights[subj['name']]
            raw_minutes = (weight / total_weight) * available_min
            duration    = max(15, round(raw_minutes / 15) * 15)
            pct         = round((subj['marks'] / subj['total_marks'] * 100), 1) if subj['total_marks'] else 0

            schedule.append({
                'subject'   : subj['name'],
                'date'      : str(study_date),
                'duration'  : duration,
                'priority'  : _get_priority_label(pct),
                'percentage': pct,
                'credits'   : subj.get('credits', 3),
            })

    return schedule


def get_daily_recommendation(subjects):
    if not subjects:
        return []

    weights      = _calculate_weights(subjects)
    total_weight = sum(weights.values())

    result = []
    for s in subjects:
        pct = round((s['marks'] / s['total_marks'] * 100), 1) if s['total_marks'] else 0
        w   = weights[s['name']]
        result.append({
            'name'        : s['name'],
            'percentage'  : pct,
            'priority'    : _get_priority_label(pct),
            'weight_share': round(w / total_weight * 100, 1),
        })

    result.sort(key=lambda x: x['weight_share'], reverse=True)
    return result