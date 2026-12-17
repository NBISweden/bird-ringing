"""
This will eventually be configurable and exposed via the API, but for now rules are hard-coded here.

Formatting of ring numbers for display.
Ring numbers are displayed 8 characters wide padded with blanks, or 10 if they
don't fit in 8. EURING ring numbers are displayed 10 characters wide padded
with periods. Ring numbers that don't fit any of the widths are not padded.
"""

RING_NUMBER_WIDTHS = (8, 10)
RING_NUMBER_PADDING = " "
EURING_RING_NUMBER_WIDTHS = (10,)
EURING_RING_NUMBER_PADDING = "."


def format_ring_number(
    prefix: str, number_of_digits: int, is_euring: bool, number: int
) -> str:
    """
    Formats a ring number for display. EURING ring numbers have the padding to
    the left of the rightmost row of numbers, as the EURING Exchange Code
    requires. That row also includes any digits at the end of the prefix (at least for now).
    Otherwise a prefix starting with a letter is kept to the left and the
    digits to the right with the padding in between, and other ring numbers
    are adjusted to the right.
    """
    digits = str(number).zfill(number_of_digits)
    widths, padding = (
        (EURING_RING_NUMBER_WIDTHS, EURING_RING_NUMBER_PADDING)
        if is_euring
        else (RING_NUMBER_WIDTHS, RING_NUMBER_PADDING)
    )
    length = len(prefix) + len(digits)
    width = next((w for w in widths if w >= length), length)
    fill = padding * (width - length)
    if is_euring:
        ring_number = prefix + digits
        row_start = len(ring_number.rstrip("0123456789"))
        return f"{ring_number[:row_start]}{fill}{ring_number[row_start:]}"
    if prefix[:1].isalpha():
        return f"{prefix}{fill}{digits}"
    return f"{fill}{prefix}{digits}"
