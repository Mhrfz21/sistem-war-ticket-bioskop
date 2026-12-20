def generate_seat_numbers(total_seats: int) -> list[str]:
    """Generate the canonical seat labels used by the UI and booking rules."""
    if total_seats < 0:
        raise ValueError("total_seats tidak boleh negatif")

    seats: list[str] = []
    for index in range(total_seats):
        row_number = index // 10
        column_number = index % 10 + 1
        row_label = (
            chr(65 + row_number)
            if row_number < 26
            else f"R{row_number + 1}"
        )
        seat_number = (
            f"{row_label}{column_number}"
            if row_number < 26
            else f"{row_label}-{column_number}"
        )
        seats.append(seat_number)

    return seats
