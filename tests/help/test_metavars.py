import pytest
from click.testing import CliRunner
from inline_snapshot import snapshot

import rich_click
from rich_click import RichHelpConfiguration
from tests.conftest import load_command_from_module


@pytest.fixture
def cli() -> rich_click.RichCommand:
    cmd = load_command_from_module("tests.help.fixtures.metavars")
    return cmd


def test_metavars_help(cli_runner: CliRunner, cli: rich_click.RichCommand) -> None:
    result = cli_runner.invoke(cli, "--help")
    assert result.exit_code == 0
    assert result.stdout == snapshot("""\
                                                                                                    \n\
 Usage: cli [OPTIONS]                                                                               \n\
                                                                                                    \n\
 My amazing tool does all the things.                                                               \n\
 This is a minimal example based on documentation from the 'click' package.                         \n\
 You can try using --help at the top level and also for specific group subcommands.                 \n\
                                                                                                    \n\
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --debug                                               Enable debug mode.                         │
│ --number  [one|two|three|four|five|six|seven|eight|n  This click choice has loads of options.    │
│           ine|ten|eleven|twelve|thirteen|fourteen|fi                                             │
│           fteen|sixteen|seventeen|eighteen|nineteen|                                             │
│           twenty|twenty-one|twenty-two|twenty-three|                                             │
│           twenty-four|twenty-five|twenty-six|twenty-                                             │
│           seven|twenty-eight|twenty-nine|thirty]                                                 │
│ --help                                                Show this message and exit.                │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
""")
    assert result.stderr == snapshot("")


def test_metavars_help_flipped(cli_runner: CliRunner, cli: rich_click.RichCommand) -> None:
    with pytest.warns(PendingDeprecationWarning, match=r"`show_metavars_column=` will be deprecated.*"):
        with pytest.warns(PendingDeprecationWarning, match=r"`append_metavars_help=` will be deprecated.*"):
            cfg = RichHelpConfiguration.load_from_globals(show_metavars_column=False, append_metavars_help=True)
    cli = rich_click.rich_config(help_config=cfg)(cli)

    result = cli_runner.invoke(cli, "--help")
    assert result.exit_code == 0
    assert result.stdout == snapshot("""\
                                                                                                    \n\
 Usage: cli [OPTIONS]                                                                               \n\
                                                                                                    \n\
 My amazing tool does all the things.                                                               \n\
 This is a minimal example based on documentation from the 'click' package.                         \n\
 You can try using --help at the top level and also for specific group subcommands.                 \n\
                                                                                                    \n\
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --debug   Enable debug mode.                                                                     │
│ --number  This click choice has loads of options.                                                │
│           (one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fift │
│           een|sixteen|seventeen|eighteen|nineteen|twenty|twenty-one|twenty-two|twenty-three|twen │
│           ty-four|twenty-five|twenty-six|twenty-seven|twenty-eight|twenty-nine|thirty)           │
│ --help    Show this message and exit.                                                            │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
""")
    assert result.stderr == snapshot("")


def test_metavars_help_flipped_help_string(cli_runner: CliRunner, cli: rich_click.RichCommand) -> None:
    with pytest.warns(PendingDeprecationWarning, match=r"`show_metavars_column=` will be deprecated.*"):
        with pytest.warns(PendingDeprecationWarning, match=r"`append_metavars_help=` will be deprecated.*"):
            cfg = RichHelpConfiguration.load_from_globals(
                show_metavars_column=False, append_metavars_help=True, append_metavars_help_string="\\[choices: {}]"
            )
    cli = rich_click.rich_config(help_config=cfg)(cli)

    result = cli_runner.invoke(cli, "--help")
    assert result.exit_code == 0
    assert result.stdout == snapshot("""\
                                                                                                    \n\
 Usage: cli [OPTIONS]                                                                               \n\
                                                                                                    \n\
 My amazing tool does all the things.                                                               \n\
 This is a minimal example based on documentation from the 'click' package.                         \n\
 You can try using --help at the top level and also for specific group subcommands.                 \n\
                                                                                                    \n\
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --debug   Enable debug mode.                                                                     │
│ --number  This click choice has loads of options. [choices:                                      │
│           one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifte │
│           en|sixteen|seventeen|eighteen|nineteen|twenty|twenty-one|twenty-two|twenty-three|twent │
│           y-four|twenty-five|twenty-six|twenty-seven|twenty-eight|twenty-nine|thirty]            │
│ --help    Show this message and exit.                                                            │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
""")
    assert result.stderr == snapshot("")


def test_count_option_has_no_metavar(cli_runner: CliRunner) -> None:
    @rich_click.command()
    @rich_click.option("-v", "--verbose", count=True, help="Increase verbosity.")
    @rich_click.option("-q", "--quiet", count=True, metavar="LEVEL", help="Reduce verbosity.")
    def cli(verbose: int, quiet: int) -> None:
        """Count options take no value, so they get no metavar."""

    result = cli_runner.invoke(cli, "--help")
    assert result.exit_code == 0
    assert result.stdout == snapshot("""\
                                                                                                    \n\
 Usage: cli [OPTIONS]                                                                               \n\
                                                                                                    \n\
 Count options take no value, so they get no metavar.                                               \n\
                                                                                                    \n\
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --verbose  -v  Increase verbosity.                                                               │
│ --quiet    -q  Reduce verbosity.                                                                 │
│ --help         Show this message and exit.                                                       │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
""")


def test_count_option_has_no_metavar_appended(cli_runner: CliRunner) -> None:
    @rich_click.command()
    @rich_click.option("-v", "--verbose", count=True, help="Increase verbosity.")
    def cli(verbose: int) -> None:
        """Count options take no value, so they get no metavar."""

    with pytest.warns(PendingDeprecationWarning):
        cfg = RichHelpConfiguration.load_from_globals(show_metavars_column=False, append_metavars_help=True)
    cli = rich_click.rich_config(help_config=cfg)(cli)

    result = cli_runner.invoke(cli, "--help")
    assert result.exit_code == 0
    assert result.stdout == snapshot("""\
                                                                                                    \n\
 Usage: cli [OPTIONS]                                                                               \n\
                                                                                                    \n\
 Count options take no value, so they get no metavar.                                               \n\
                                                                                                    \n\
╭─ Options ────────────────────────────────────────────────────────────────────────────────────────╮
│ --verbose  -v  Increase verbosity.                                                               │
│ --help         Show this message and exit.                                                       │
╰──────────────────────────────────────────────────────────────────────────────────────────────────╯
""")
