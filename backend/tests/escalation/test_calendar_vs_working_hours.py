from datetime import datetime, timezone as dt_tz
from apps.escalation.services import add_working_hours


def test_working_hours_skips_weekends_and_after_hours():
    # Friday 16:00 UTC + 2 working hours -> Monday 10:00 UTC
    friday_4pm = datetime(2026, 12, 18, 16, 0, tzinfo=dt_tz.utc)
    result = add_working_hours(friday_4pm, 2)
    assert result.weekday() == 0  # Monday
    assert result.hour == 10
