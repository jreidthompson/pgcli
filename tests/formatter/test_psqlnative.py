from cli_helpers.tabular_output import TabularOutputFormatter

from pgcli.main import PGCli
from pgcli.packages.formatter.psqlnative import adapter
from pgcli.packages.formatter.psqlnative import register_new_formatter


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


def test_registered_formatter_can_be_selected():
    register_new_formatter(TabularOutputFormatter)
    formatter = TabularOutputFormatter(format_name="psql-native")

    output = list(formatter.format_output([[1155985, "a string"]], ["id", "text"]))

    assert output == [
        "   id    |   text",
        "---------+----------",
        " 1155985 | a string",
    ]


def test_pgcli_registers_native_format_for_selection():
    pgcli = PGCli()

    assert "psql-native" in pgcli.formatter.supported_formats
    assert list(pgcli.change_table_format("psql-native")) == [
        (None, None, None, "Changed table format to psql-native")
    ]
