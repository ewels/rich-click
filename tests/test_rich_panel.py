from __future__ import annotations

from typing import cast

import click
import pytest
from rich.console import Console
from rich.table import Table
from rich.text import Text

from rich_click import (
    RichCommandPanel,
    RichContext,
    RichGroup,
    RichHelpFormatter,
    RichOptionPanel,
    group,
)


@pytest.fixture
def cli() -> RichGroup:
    @group(no_args_is_help=False)
    @click.option("--foo", help="Foo help.")
    def cli(foo: str | None) -> None:
        """A CLI."""

    @cli.command()
    def bar() -> None:
        """Bar help."""

    return cli


def test_option_panel_get_table_builds_styled_table_without_rows(cli: RichGroup) -> None:
    with cli.make_context("cli", []) as ctx:
        rich_ctx = cast(RichContext, ctx)
        formatter = rich_ctx.make_formatter()
        panel = RichOptionPanel("Options", options=["--foo"], table_styles={"show_lines": True})
        table = panel.get_table(cli, rich_ctx, formatter)
        assert isinstance(table, Table)
        assert table.row_count == 0
        assert table.show_lines is True

        panel.add_rows(table, cli, rich_ctx, formatter)
        assert table.row_count == 1


def test_command_panel_get_table_adds_columns_without_rows(cli: RichGroup) -> None:
    with cli.make_context("cli", []) as ctx:
        rich_ctx = cast(RichContext, ctx)
        formatter = rich_ctx.make_formatter()
        panel = RichCommandPanel("Commands", commands=["bar"])
        table = panel.get_table(cli, rich_ctx, formatter)
        assert isinstance(table, Table)
        assert table.row_count == 0
        assert len(table.columns) == 2

        panel.add_rows(table, cli, rich_ctx, formatter)
        assert table.row_count == 1


def test_custom_table_class_is_used_for_table_construction(cli: RichGroup) -> None:
    class CustomTable(Table):
        pass

    with cli.make_context("cli", []) as ctx:
        rich_ctx = cast(RichContext, ctx)
        formatter = rich_ctx.make_formatter()
        panel = RichOptionPanel("Options", options=["--foo"])
        panel.table_class = CustomTable
        table = panel.get_table(cli, rich_ctx, formatter)
        assert isinstance(table, CustomTable)
        assert table.row_count == 0

        table.show_header = True
        table.add_column("Extra")
        table.add_row(Text("value"))
        console = Console(width=60, color_system=None)
        with console.capture() as capture:
            console.print(table)
        rendered = capture.get()
        assert "Extra" in rendered
        assert "value" in rendered


def test_rich_panel_can_be_printed_directly_after_render(cli: RichGroup) -> None:
    with cli.make_context("cli", []) as ctx:
        rich_ctx = cast(RichContext, ctx)
        formatter = rich_ctx.make_formatter()
        panel = RichOptionPanel("Options", options=["--foo"], help="Panel help.")
        rendered_panel = panel.render(cli, rich_ctx, cast(RichHelpFormatter, formatter))

        console = Console(width=100, color_system=None, force_terminal=True)
        with console.capture() as capture:
            console.print(rendered_panel)
        expected = capture.get()
        with console.capture() as capture:
            console.print(panel)
        assert capture.get() == expected


def test_rich_panel_raises_if_printed_before_render() -> None:
    panel = RichOptionPanel("Options")
    console = Console(width=80)
    with pytest.raises(RuntimeError, match="not been rendered yet"):
        console.print(panel)
