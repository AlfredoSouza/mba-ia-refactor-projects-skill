"""Compatibility helpers; domain rules have one owner."""
from domain import percentage as calculate_percentage


def format_date(value):
    return str(value) if value is not None else None
