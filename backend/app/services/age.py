"""Age-group engine (Section 4.1 — mesin penyesuaian usia).

Computes a child's current age and maps it to one of the six product
age groups. The group is a *product grouping*, never a diagnostic claim.
"""
from datetime import date, datetime

AGE_GROUPS = ("0-2", "3-5", "6-9", "10-12", "13-15", "16-18")
AGE_GROUP_RANGES = {
    "0-2": (0, 2),
    "3-5": (3, 5),
    "6-9": (6, 9),
    "10-12": (10, 12),
    "13-15": (13, 15),
    "16-18": (16, 18),
}


def compute_age(birth_date: datetime | date, today: date | None = None) -> int:
    today = today or date.today()
    born = birth_date.date() if isinstance(birth_date, datetime) else birth_date
    age = today.year - born.year
    if (today.month, today.day) < (born.month, born.day):
        age -= 1
    return max(age, 0)


def age_group_for(age: int) -> str:
    for group, (lo, hi) in AGE_GROUP_RANGES.items():
        if lo <= age <= hi:
            return group
    return "16-18" if age > 18 else "0-2"


def age_group_for_birth(birth_date: datetime | date) -> str:
    return age_group_for(compute_age(birth_date))


def age_range_bounds(group: str) -> tuple[int, int]:
    return AGE_GROUP_RANGES[group]
