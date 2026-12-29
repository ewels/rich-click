import io

import pytest
from click import unstyle
from rich.console import Console
from rich.prompt import Prompt
from rich.style import Style

import rich_click
import rich_click.terminal_background as terminal_background
from rich_click.testing import CliRunner


def test_context_console_uses_configured_styles_and_live_output() -> None:
    @rich_click.command()
    @rich_click.rich_config(
        {"style_option": "green", "style_metavar": "cyan", "style_option_default": "yellow", "color_system": "standard"}
    )
    @rich_click.pass_context
    def cli(ctx: rich_click.RichContext) -> None:
        assert ctx.console.get_style("prompt") == Style.parse("green")
        assert ctx.console.get_style("prompt.choices") == Style.parse("cyan")
        assert ctx.console.get_style("prompt.default") == Style.parse("yellow")
        assert ctx.console.get_style("option") == Style.parse("green")
        assert ctx.console is ctx.console
        answer = Prompt.ask("Name", choices=["Ada", "Grace"], default="Grace", console=ctx.console)
        ctx.console.print(f"Hello {answer}")

    result = CliRunner().invoke(cli, input="Ada\n", color=True)
    assert result.exception is None
    assert unstyle(result.stdout) == "Name [Ada/Grace] (Grace): Ada\nHello Ada\n"
    assert "\x1b[36m[Ada/Grace]\x1b[0m" in result.stdout


def test_formatter_is_separate_from_live_console() -> None:
    @rich_click.command()
    def cli() -> None:
        """Example command."""

    ctx = rich_click.RichContext(cli)
    with ctx.console.capture() as captured:
        help_text = cli.get_help(ctx)
    assert captured.get() == ""
    assert "Example command." in help_text
    assert ctx.make_formatter().console is not ctx.console


def test_child_context_uses_its_own_theme() -> None:
    command = rich_click.RichCommand(name="cli")
    parent = rich_click.RichContext(command, rich_help_config={"style_option": "green"})
    child = rich_click.RichContext(command, parent=parent, rich_help_config={"style_option": "red"})
    assert parent.console.get_style("option") == Style.parse("green")
    assert child.console.get_style("option") == Style.parse("red")


def test_explicit_console_is_preserved_and_inherited() -> None:
    command = rich_click.RichCommand(name="cli")
    console = Console(file=io.StringIO(), record=True)
    parent = rich_click.RichContext(command, rich_console=console)
    child = rich_click.RichContext(command, parent=parent)
    assert parent.console is console
    assert child.console is console
    assert child.make_formatter().console is console


def test_help_export_uses_formatter_after_accessing_live_console() -> None:
    @rich_click.command(context_settings={"export_console_as": "html", "help_to_stderr": True})
    @rich_click.pass_context
    def cli(ctx: rich_click.RichContext) -> None:
        ctx.console.print("callback")

    ctx = rich_click.RichContext(cli, export_console_as="html")
    with ctx.console.capture() as captured:
        exported_help = cli.get_help(ctx)
    assert captured.get() == ""
    assert "<!DOCTYPE html>" in exported_help
    assert "--help" in exported_help

    result = CliRunner().invoke(cli, ["--help"])
    assert result.exception is None
    assert result.stdout == ""
    assert "<!DOCTYPE html>" in result.stderr
    assert "callback" not in result.stderr


def test_live_console_resolves_background_theme_lazily(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[None] = []

    def detect() -> str:
        calls.append(None)
        return "light"

    monkeypatch.setattr(terminal_background, "detect_background", detect)
    command = rich_click.RichCommand(name="cli")
    ctx = rich_click.RichContext(command, rich_help_config={"theme": "dark:nord-modern,light:solarized-modern"})
    assert calls == []
    console = ctx.console
    assert calls == [None]
    assert console is ctx.console
    assert calls == [None]
