from cli_helpers.utils import strip_ansi


def _display_width(value):
    """Return the approximate terminal width of a formatted value."""
    value = strip_ansi(str(value))
    return sum(2 if ord(char) > 255 else 1 for char in value)


def _is_numeric_column(column_types, rows, index):
    if column_types and index < len(column_types):
        return column_types[index] in (int, float)
    values = [row[index] for row in rows if row[index] is not None]
    return bool(values) and all(isinstance(value, (int, float)) for value in values)


def adapter(data, headers, column_types=None, missing_value="<null>", **kwargs):
    """Format data as psql's aligned table, without an outer border."""
    rows = [list(row) for row in data]
    if not headers:
        for row in rows:
            yield " ".join(missing_value if value is None else str(value) for value in row)
        return

    numeric = [_is_numeric_column(column_types, rows, index) for index in range(len(headers))]
    rows = [[missing_value if value is None else str(value) for value in row] for row in rows]
    widths = [
        max(
            [_display_width(header)] + [_display_width(row[index]) for row in rows],
        )
        for index, header in enumerate(headers)
    ]

    def cell(value, width, alignment="left"):
        padding = max(0, width - _display_width(value))
        left_padding = padding if alignment == "right" else padding // 2 if alignment == "center" else 0
        right_padding = padding - left_padding
        return " " + (" " * left_padding) + value + (" " * right_padding) + " "

    yield "|".join(cell(header, width, alignment="center") for header, width in zip(headers, widths)).rstrip()
    yield "+".join("-" * (width + 2) for width in widths)
    for row in rows:
        yield "|".join(
            cell(value, width, alignment="right" if numeric[index] else "left")
            for index, (value, width) in enumerate(zip(row, widths))
        ).rstrip()


def register_new_formatter(TabularOutputFormatter):
    TabularOutputFormatter.register_new_formatter("psql-native", adapter, (), {})
