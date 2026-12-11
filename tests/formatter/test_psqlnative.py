from pgcli.packages.formatter.psqlnative import adapter


def test_adapter_matches_psql_aligned_output():
    data = [[1155985, "2026-12-11 09:55:46.659117-05", "a string"]]
    headers = ["id", "now", "text"]

    output = list(adapter(data, headers))

    assert output == [
        "   id    |              now              |   text",
        "---------+-------------------------------+----------",
        " 1155985 | 2026-12-11 09:55:46.659117-05 | a string",
    ]


def test_adapter_uses_display_width_for_wide_characters():
    output = list(adapter([["魚"]], ["列"]))

    assert output == [
        " 列",
        "----",
        " 魚",
    ]


def test_adapter_formats_rows_without_headers_and_replaces_nulls():
    output = list(adapter([[1, None], [2, "two"]], [], missing_value="(null)"))

    assert output == ["1 (null)", "2 two"]
