"""
This will eventually be configurable and exposed via the API, but for now rules are hard-coded here.

Formatting of ring numbers for display.
Ring numbers are displayed in the EURING format: 10 characters wide, padded
with periods. Ring numbers that don't fit in 10 characters are not padded.
"""

RING_NUMBER_WIDTH = 10
RING_NUMBER_PADDING = "."


def format_ring_number(prefix: str, number_of_digits: int, number: int) -> str:
    """
    Formats a ring number for display. The padding goes to the left of the
    rightmost row of numbers, as the EURING Exchange Code requires. That row
    also includes any digits at the end of the prefix (at least for now).
    """
    digits = str(number).zfill(number_of_digits)
    ring_number = prefix + digits
    fill = RING_NUMBER_PADDING * (RING_NUMBER_WIDTH - len(ring_number))
    row_start = len(ring_number.rstrip("0123456789"))
    return f"{ring_number[:row_start]}{fill}{ring_number[row_start:]}"
