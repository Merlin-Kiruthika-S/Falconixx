"""
utils/analytics.py
Performance analytics and Focus Score computation for Falconix.
"""

from datetime import datetime, date, timedelta
from collections import defaultdict


def compute_focus_score(sessions):
    if not sessions:
        return 0

    today      = date.today()
    week_start = today - timedelta(days=6)

    week_sessions = [
        s for s in sessions
        if s.get('scheduled_date') and
           week_start <= datetime.strptime(s['scheduled_date'], '%Y-%m-%d').date() <= today
    ]

    planned   = len([s for s in week_sessions if s['status'] in ('planned', 'completed')])
    completed = len([s for s in week_sessions if s['status'] == 'completed'])
    consistency = (completed / planned * 100) if planned else 0

    TARGET_HOURS = 28
    actual_hours = sum(
        (s.get('actual_duration_minutes') or 0) for s in week_sessions if s['status'] == 'completed'
    ) / 60
    hours_score = min(100, (actual_hours / TARGET_HOURS) * 100)

    focus_score = round(consistency * 0.6 + hours_score * 0.4)
    return min(100, max(0, focus_score))


def get_performance_data(subjects):
    if not subjects:
        return {
            'average_percentage': 0,
            'highest'           : None,
            'lowest'            : None,
            'subjects'          : [],
        }

    enriched = []
    for s in subjects:
        pct = round((s['marks'] / s['total_marks'] * 100), 2) if s['total_marks'] else 0
        enriched.append({
            'name'       : s['name'],
            'marks'      : s['marks'],
            'total_marks': s['total_marks'],
            'percentage' : pct,
            'grade'      : _pct_to_grade(pct),
            'credits'    : s.get('credits', 3),
        })

    enriched.sort(key=lambda x: x['percentage'], reverse=True)
    avg = round(sum(e['percentage'] for e in enriched) / len(enriched), 1)

    return {
        'average_percentage': avg,
        'highest'           : enriched[0]  if enriched else None,
        'lowest'            : enriched[-1] if enriched else None,
        'subjects'          : enriched,
    }


def get_weak_subjects(subjects, threshold=60.0):
    weak = []
    for s in subjects:
        pct = round((s['marks'] / s['total_marks'] * 100), 1) if s['total_marks'] else 0
        if pct < threshold:
            weak.append({
                'name'          : s['name'],
                'percentage'    : pct,
                'gap'           : round(threshold - pct, 1),
                'recommendation': _get_recommendation(s['name'], pct),
            })

    weak.sort(key=lambda x: x['percentage'])
    return weak


def get_weekly_hours(sessions):
    today      = date.today()
    week_start = today - timedelta(days=6)
    daily      = defaultdict(float)

    for s in sessions:
        if s.get('status') == 'completed' and s.get('scheduled_date'):
            d = datetime.strptime(s['scheduled_date'], '%Y-%m-%d').date()
            if week_start <= d <= today:
                daily[str(d)] += (s.get('actual_duration_minutes') or 0) / 60

    result = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        result.append({
            'date' : str(day),
            'label': day.strftime('%a'),
            'hours': round(daily[str(day)], 2),
        })
    return result


def _pct_to_grade(pct):
    if pct >= 90: return 'A+'
    if pct >= 80: return 'A'
    if pct >= 70: return 'B+'
    if pct >= 60: return 'B'
    if pct >= 50: return 'C'
    if pct >= 40: return 'D'
    return 'F'


def _get_recommendation(subject_name, pct):
    if pct < 30:
        return f"Start from basics — revisit fundamentals of {subject_name}. Spend 90 min/day."
    elif pct < 50:
        return f"Focus on core concepts in {subject_name}. Use past papers and active recall."
    elif pct < 60:
        return f"You're close! Identify specific weak topics in {subject_name} and drill them."
    else:
        return f"Keep practising {subject_name} — consistent review will push you above 60%."