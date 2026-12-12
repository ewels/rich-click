# Changelog

## Unreleased

- Fixed count options (`count=True`) showing an `INTEGER RANGE` metavar in help output, where Click shows none.
- Added light/dark terminal background detection. Themes can now be given as a pair, e.g. `RICH_CLICK_THEME="dark:nord-modern,light:solarized-modern"`, and `rich_click.detect_background()` is available for custom styles. Detection only runs when help or errors are rendered; set `RICH_CLICK_BACKGROUND=dark|light` to override it.
- Added `nord_light` and `dracula_light` color palettes. The `nord` and `dracula` palettes switch to these automatically on light terminal backgrounds.
- Fixed a subcommand's own `theme` in `rich_config()` being ignored when the parent command also had a theme.
- Rewrote the API docstrings in consistent Google style, so the API reference shows parameter tables, notes, warnings and deprecations. Ruff now checks docstrings against the Google convention. Docstrings copied from Click no longer show Click's version notes.
- Fixed `version_option()` without a `version` or `package_name` showing rich-click's own version instead of the version of the package that uses it.
- Fixed `RichGroup.add_command()` ignoring the command's own `aliases` and `panel` unless `aliases` or `panel` was also passed to `add_command()`.
- Fixed `RichContext` ignoring a `parent` context passed as a positional argument.
- Added `rich_click.testing.CliRunner`, a drop-in replacement for Click's `CliRunner` that feeds `input` to Rich prompts (including password prompts) and isolates Rich's global console. [[#232](https://github.com/ewels/rich-click/issues/232)]
- Added reStructuredText support with `text_markup="rst"`, via the optional `rich-click[rst]` extra ([rich-rst](https://github.com/wasi-master/rich-rst)). [[#172](https://github.com/ewels/rich-click/issues/172)]
- Added a `UserWarning` when markup options conflict: both `use_markdown` and `use_rich_markup` set, or either one set alongside `text_markup`.
- Fixed `rich_config()` eagerly importing `rich` during normal (non-help) execution, slowing CLI startup.
- Added a new `square` theme format: the default `box` format with square corners instead of rounded ones.
- Dropped support for Python 3.8 and 3.9; the minimum supported version is now Python 3.10.
- Modernised the codebase to Python 3.10+ syntax (PEP 604 unions, built-in generics) and removed version-conditional shims for Python <3.10.
- Docs are now built with [Astro Starlight](https://starlight.astro.build/) instead of ProperDocs, using Astro's Rust-based Sätteri Markdown processor for faster builds. The site keeps the same URLs, versioned deploys, styling and features as before.
- Fixed some broken docs links; broken links and anchors now fail the docs build (via `starlight-links-validator`).
- Fixed docs versioning, so that a released version no longer keeps the `prerelease` alias alongside `latest`. [[#343](https://github.com/ewels/rich-click/pull/343)] ([@dwreeves](https://github.com/dwreeves))
- Redesigned `__init__.py` to avoid surfacing click's `DeprecationWarning` going forward.
- Added `align_columns_across_panels` config option, on by default, which lines up the columns of every panel with each other instead of sizing each panel's table on its own. A column is sized by the entries that reach past it, so an option with no short form or metavar runs on under those columns rather than widening the one it is in. Set it to `False` for the previous layout. [[#34](https://github.com/ewels/rich-click/issues/34)]
- Deprecated `style_commands_table_column_width_ratio`, which truncates a long command name to hold a fixed proportion; `wrap_long_options` and `align_columns_across_panels` now cover what it was for. Setting it raises a `DeprecationWarning` and keeps command panels out of the alignment pass, so that an explicit ratio still decides their column widths. [[#111](https://github.com/ewels/rich-click/issues/111)]
- Added `wrap_long_options` config option, defaulting to `40` characters, which keeps an entry whose columns before the help are wider than that from setting the column width for a whole panel, and caps how wide those columns grow to hold an entry spilling across them. Such an entry first spills into the columns it leaves empty to its right, and moves its help text to the line below when that is not room enough. Pass a `float` instead for a fraction of the panel's width, or a callable taking the panel's width and returning either. Set it to `0`, a negative number, `False` or `None` to turn it off.
- `align_columns_across_panels` and `wrap_long_options` both change the default help output of every CLI, so snapshot tests of help screens will need updating.
- Fixed per-panel column types being ignored when picking table headers.
- Removed dead option-string formatting left over in `get_parameter_rich_table_row()`.
- Fixed `patch_typer()` crashing on `typer>=0.26.0`; it now warns and leaves Typer unpatched instead of raising. [[#330](https://github.com/ewels/rich-click/issues/330)]
- Added optional support for asyncclick 8.2.2.2 and newer on Python 3.11+, and 8.3.0.3 and newer on Python 3.10, including rich help, errors, panels, aliases, and configuration decorators. [[#336](https://github.com/ewels/rich-click/pull/336)] ([@gabloe](https://github.com/gabloe))

## Version 1.9.9 (2026-09-05)

- Fixed `ctx.forward()` not working with commands patched via `rich_click.patch()`. [[#351](https://github.com/ewels/rich-click/pull/351)] (issue [#338](https://github.com/ewels/rich-click/issues/338))
- Added support for Click 8.5 (resolved `DeprecationWarning`s) [[#350](https://github.com/ewels/rich-click/pull/350)] ([@happykust](https://github.com/happykust))

Development tooling changes (no changes to the installed library):

- Removed optional dependencies (`dev` and `docs`); swapped to [dependency groups](https://peps.python.org/pep-0735/) so they are no longer published as package metadata.
- Switched from [pre-commit](https://pre-commit.com/) to [prek](https://github.com/j178/prek), and replaced `.pre-commit-config.yaml` with `prek.toml`.
  - Contributors should re-run `prek install` to replace their old git hook.
- Replaced Black with `ruff format`.
- Docs are now built with [ProperDocs](https://properdocs.org/) + other docs fixes.

## Version 1.9.8 (2026-05-28)

- Fixed regression in patching with Click 8.4.0.
- Warn about regression in Typer ≥0.26.0 patching. (No fix currently.)

## Version 1.9.7 (2026-01-30)

- Fix `click_version` check when build metadata is included. [[#324](https://github.com/ewels/rich-click/pull/324)] ([@ccoulombe](https://github.com/ccoulombe))

## Version 1.9.6 (2026-01-21)

- Fix minor Typer incompatibilities, most notably default panel placements.
- Added `default_panels_first` config option which places default panels above user-defined panels.
- Fix to `.pyi` file [[#319](https://github.com/ewels/rich-click/pull/319)] ([@nemowang2003](https://github.com/nemowang2003))

## Version 1.9.5 (2025-12-21)

- Fix `no_args_is_help` for Typer CLIs. [[#313](https://github.com/ewels/rich-click/issues/313)]
- Fix strange encoding issue on Windows in GH Actions [[#314](https://github.com/ewels/rich-click/issues/314)]

## Version 1.9.4 (2025-10-24)

- Added Typer 0.20 support
- Fix lack of support for `flag_value=...`.

## Version 1.9.3 (2025-10-09)

- Fixed subcommand discovery in help text. Behavior should now be the same as `1.8`. [[#304](https://github.com/ewels/rich-click/pull/304)]

## Version 1.9.2 (2025-10-04)

- Fixed legacy windows rendering
- Fix issue with parent `click.Group` and child `rich_click.RichCommand` error formatter not resolving.
- Add headers to tables (by default these are not shown).

## Version 1.9.1 (2025-09-20)

- Fixed bug where running the `rich-click` CLI on a `@rich_click.argument()` sometimes caused arguments show up in the option panel when it shouldn't.
- Slightly reduced horizontal padding of the `modern` theme format.
- Fixed Click 8.3 compatibility with rendering defaults in help text.

## Version 1.9.0 (2025-09-16)

> [!WARNING]
> Version 1.9.0 deprecates support for a lot of old versions of things:
>
> - **Python 3.7 support is removed.** The minimum supported Python version is 3.8.
> - **Click 7 support is removed.** The minimum supported Click version is 8.0.
> - **Rich 10 and 11 support is removed.** The minimum supported Rich version is 12.

> [!WARNING]
> Version 1.9.0 introduces a minor breaking change:
> The `DEFAULT_STRING`, `ENVVAR_STRING`, `REQUIRED_STRING`, and `DEPRECATED_STRING` config options are now rendered with `Text.from_markup`.
> So for example, `REQUIRED_STRING = "[required]"` would be rendered as Rich markup.
> You must now escape the rich markup: `REQUIRED_STRING = "\\[required]"`

**Big changes:**

- **Themes!** Check them out with `rich-click --themes`.
- **Typer support:** `rich-click typer_app --help`.
- **RichPanels** API introduced. This replaces the "groups" feature going forward (although groups will continue to be supported).
    - `@click.option_panel()`
    - `@click.command_panel()`
- **IDE tab completion support for decorators**. Now you should no longer need to guess what goes in `@click.option()` or `@click.command(context_settings=...)` etc.
- **Help for arguments:** `help=` is now a valid kwarg for `@click.argument()` decorator. See docs for more information.

**Small changes:**

- "Deprecated" text properly handled and stylized in all places.
- Command aliases: `@cli.command(aliases=["foo"])`
- Improved `rich-click` CLI usability: improved patching and improved script detection+execution.
- `context_settings={"help_to_stderr": True}` support.
- Added suite of `padding_*` config options to control padding.
  - Better newline handling:
    - Unordered lists create newlines in help text, e.g. `"\n- foo\n- bar"` or `"\n* foo\n* bar"`
    - Newline control in help text with `text_paragraph_linebreaks` config option.
- Added a few `text_*` config options, including notably `text_kwargs` which can control code styles in Markdown.

**Backend (mostly invisible) changes:**

- Overhauled our test suite to use **inline-snapshot**! 😁
- Improved test coverage and CI.
- `typing_extensions` now only required for < Python 3.11.
- `RichHelpFormatter` now defers printing by default if a user does not specify a Console. [[#231](https://github.com/ewels/rich-click/pull/231)] (With contributions from [@ofek](https://github.com/ofek))
    - This more closely aligns the `RichHelpFormatter` with how base Click works.
- Significant refactors to help text rendering.
- Reintroduced deprecation warnings for a couple of features deprecated in 1.8.
- There was an issue where the `rich.highlighter` module could load during CLI execution. We now assert in unit-tests that no `rich` modules are loaded during code execution, so going forward, `rich` imports should no longer ever be a side-effect of CLI execution.

## Version 1.8.9 (2025-05-19)

Click 8.2 support:

- Fix deprecation warning in Click 8.2. [[#239](https://github.com/ewels/rich-click/pull/239)] ([@finsberg](https://github.com/finsberg))
- Fix typing incompatibilities with Click 8.2. [[#240](https://github.com/ewels/rich-click/pull/240), [#242](https://github.com/ewels/rich-click/pull/242)] ([@finsberg](https://github.com/finsberg))
- Fixed `no_args_is_help=True` with Click 8.2: [[#241](https://github.com/ewels/rich-click/issues/241)]
- Added Click 8.2's support for `Parameter.deprecated: str | bool` [[#242](https://github.com/ewels/rich-click/pull/242)]

## Version 1.8.8 (2025-03-09)

- Make text wrap instead of using ellipses for overflowing metavars in options tables.
- Added `--errors-in-output-format` flag to `rich-click` CLI.
- Actually fixed regression in stderr handling [[#164](https://github.com/ewels/rich-click/issues/164)].

## Version 1.8.7 (2025-03-08)

- Add ability to turn off option/command deduplication in groups [[#226](https://github.com/ewels/rich-click/issues/226)]
- Fix regression in stderr handling [[#164](https://github.com/ewels/rich-click/issues/164)]

## Version 1.8.6 (2025-02-19)

- Fix incompatibility with click 8.2.0. [[#224](https://github.com/ewels/rich-click/pull/224)] ([@ppentchev](https://github.com/ppentchev))

## Version 1.8.5 (2024-12-01)

- Fix issue with error messages not using user-defined styles. [[#215](https://github.com/ewels/rich-click/pull/215)] ([@sankarngrjn](https://github.com/sankarngrjn))

## Version 1.8.4 (2024-11-12)

- Support `rich.text.Text()` objects for `header_text`, `footer_text`, `errors_suggestion`, and `errors_epilogue`.

## Version 1.8.3 (2023-06-09)

- Support `{cmd}` as an option/command group key when `python -m {cmd}` is the command_path.
- Fix yet another deprecation warning issue. (Sorry, sorry.)

## Version 1.8.2 (2023-05-14)

- Fix another deprecation warning issue.

## Version 1.8.1 (2023-05-07)

- Fixed bad deprecation warning with `highlighter`
- Fixed incompatibility with Click 9.

## Version 1.8.0 (2023-04-30)

- Add `--rich-config` and `--output` options to the `rich-click` CLI.
- Lazy load Rich to reduce overhead when not rendering help text. [[#154](https://github.com/ewels/rich-click/pull/154)]
- Some internal refactors. These refactors are aimed at making the abstractions more maintainable over time, more consistent, and more adept for advanced used cases.
    - `rich_click.py` is exclusively the global config; all formatting has been moved to `rich_help_rendering.py`.
    - `RichCommand` now makes use of methods in the super class: `format_usage`, `format_help_text`, `format_options`, and `format_epilog`.
    - Global `formatter` object has been removed from the code.
    - `highlighter` is now constructed by the `RichHelpFormatter` rather than being inside the config object.
- Added `RichHelpConfiguration.load_from_globals()` classmethod, which pulls all configuration from `rich_click.py`.
- Fix bug with regex highlighter for options and switches.
- `RichHelpConfiguration()` is now asserted to be JSON serializable, as an option for porting configurations. That said, serialization is not a fully supported feature of the high-level API, so serialize the config at your own risk.
    - Related: `highlighter` is now deprecated in `RichHelpConfiguration`; please use `highlighter_patterns` instead.
- Moved exclusively to `pyproject.toml` and removed `setup.py` / `setup.cfg`; thank you [@Stealthii](https://github.com/Stealthii)!
- Moved to `text_markup: Literal["markdown", "rich", "ansi", None]` instead of booleans.
    - The default is now `ansi` instead of `None` to help support usage of `click.style()`. `None` is still supported.
- Fixed issue where error messages would not print to `stderr` by default.
- New configuration options: [[#178](https://github.com/ewels/rich-click/pull/178)]
    - `STYLE_OPTIONS_PANEL_BOX`
    - `STYLE_COMMANDS_PANEL_BOX`
    - `STYLE_ERRORS_PANEL_BOX`
- Many quality of life improvements for command and option groups:
    - Support both `command_path` and `command.name`.
    - Added wildcard (`*`) option for command groups and option groups, with thanks to [@ITProKyle](https://github.com/ITProKyle)!
    - Resolve duplicates.
    - Better typing for option groups and command groups with `TypedDict` [[#156](https://github.com/ewels/rich-click/pull/156)]
    - Added `panel_styles` support to groups. [[#178](https://github.com/ewels/rich-click/pull/178)]
    - Allow `table_styles` and `panel_styles` to be defined for the positional arguments group.

## Version 1.7.4 (2024-03-12)

- Fixed `legacy_windows` default. [[#167](https://github.com/ewels/rich-click/issues/167)]

## Version 1.7.3 (2024-01-05)

- Fix false deprecation warning. [[#151](https://github.com/ewels/rich-click/issues/151)]

## Version 1.7.2 (2023-12-02)

- Add support for rich formatting in epilog text [[#146](https://github.com/ewels/rich-click/pull/146)]

## Version 1.7.1 (2023-10-31)

- Fix bug with `rich-click` CLI not working with Python 3.12. [[#141](https://github.com/ewels/rich-click/issues/141)]
- Fix compatibility issue with `dbt-core` CLI. [[#140](https://github.com/ewels/rich-click/issues/140)]

## Version 1.7.0 (2023-10-11)

> [!WARNING]
>
> Click 7.x support is deprecated and will be removed in a future version.
> Please update to a newer version of click.

This release comes after merging a huge pull-request from [@BrutalSimplicity](https://github.com/BrutalSimplicity) - see [#92](https://github.com/ewels/rich-click/pull/92)

- Extends Click's `HelpFormatter` class
- Creates a `HelpConfiguration` class that doubles the current module-level settings
- Added a decorator that allows the `HelpConfiguration` to be passed into Click via the supported `context_settings` argument provided by the `Command` and `Group` classes.
- The Rich Console object can also be configured per command and is distinct from the Console instance used internally by the formatter. The `RichHelpFormatter` creates a console based on the `RichHelpConfiguration` as the tight coupling between the Formatter and Click's internals make it difficult to allow the Console to be configured externally (i.e. one example is that Click expects help formatting to be buffered).
- Created a `RichContext` class to allow creation of the custom formatter.
- The Rich Command, Group, and Context now expose the `Console` and `RichHelpConfiguration` properties.
- Added contributor VSCode settings

This PR closes a number of issues:

- [#25](https://github.com/ewels/rich-click/issues/25): Add tests!
- [#90](https://github.com/ewels/rich-click/issues/90): `click.ClickException` should output to `stderr`
- [#88](https://github.com/ewels/rich-click/issues/88): Rich Click breaks contract of Click's `format_help` and its callers
- [#18](https://github.com/ewels/rich-click/issues/18): Options inherited from context settings aren't applied

In addition, we merged another large pull-request that adds **full static type-checking support** (see issue [#85](https://github.com/ewels/rich-click/issues/85)), and fixes many bugs - see PR [#126](https://github.com/ewels/rich-click/pull/126).

In addition:

- Add new style option `STYLE_COMMAND` [[#102](https://github.com/ewels/rich-click/pull/102)]
- Add new style option `WIDTH` (in addition to `MAX_WIDTH`), thanks to [@ealap](httpsd://github.com/ealap) [[#110](https://github.com/ewels/rich-click/pull/110)]
- Add new style option `STYLE_ERRORS_SUGGESTION_COMMAND` [[#136](https://github.com/ewels/rich-click/pull/136)]
- Updated styling for `Usage:` line to avoid off-target effects [[#108](https://github.com/ewels/rich-click/issues/108)]
- Click 7.x support has been deprecated. [[#117](https://github.com/ewels/rich-click/pull/117)]
- Fixed error where `ctx.exit(exit_code)` would not show nonzero exit codes.[[#114](https://github.com/ewels/rich-click/issues/114)]
- Support `click.MultiCommand`. [[#38](https://github.com/ewels/rich-click/issues/38)]:

## Version 1.6.1 (2023-01-19)

- Don't show metavars for [feature switch](https://click.palletsprojects.com/en/8.1.x/options/#feature-switches) options [[#100](https://github.com/ewels/rich-click/issues/100)] (@likewei92)

## Version 1.6.0 (2022-12-05)

- ⚠️ Removed support for Typer ⚠️
    - Please use the [native Typer functionality](https://typer.tiangolo.com/tutorial/options/help/#cli-options-help-panels) instead.
- Added self-updating automated readme screengrabs using [rich-codex](https://github.com/ewels/rich-codex)
- Fix `AssertionError` when using click command call [[#94](https://github.com/ewels/rich-click/issues/94)]

## Version 1.5.2 (2022-08-01)

> [!NOTE]
>
> As of [Typer v0.6.0](https://typer.tiangolo.com/release-notes/#060), Typer now supports rich help text natively.
> Support for Typer in rich-click is now depreciated and will be removed in a future release.

- Pin Typer version to `<0.6`
- Improve support for arguments [[#82](https://github.com/ewels/rich-click/pull/82)]
    - Fixes error with Typer arguments [[#59](https://github.com/ewels/rich-click/issues/59)]
    - Adds new style option `STYLE_ARGUMENT`
- Don't show env vars if `None` [[#84](https://github.com/ewels/rich-click/issues/84)]
- Specify `__all__` for type checkers [[#83](https://github.com/ewels/rich-click/pull/83)]

## Version 1.5.1 (2022-06-22)

- Updated pip release build CI [[#78](https://github.com/ewels/rich-click/pull/78)]
- Added missed occurence of return values when `standalone_mode` set [[#79](https://github.com/ewels/rich-click/pull/79)]

## Version 1.5.0 (2022-06-21)

- Add new `FORCE_TERMINAL` config flag to force colours even when help output is piped
    - Can also be enabled by setting environment variables `GITHUB_ACTIONS`, `FORCE_COLOR` or `PY_COLORS`
- Add new `OPTION_ENVVAR_FIRST` config flag to print environment variables before option help texts instead of after (nice for alignment if all options have an env var).
- Refactor config flag `MAX_WIDTH` to set the console `width` and not individual panels
    - Can now also be set with environment variable `TERMINAL_WIDTH`
- Fix package syntax in `setup.py` for `py.typed` [[#75](https://github.com/ewels/rich-click/pull/75)]
- Fix printing of return values when `standalone_mode` set [[#76](https://github.com/ewels/rich-click/pull/76)]

## Version 1.4.0 (2022-05-17)

- Added support for styling the tables that options and commands are displayed in [[#69](https://github.com/ewels/rich-click/issues/69)]
- Fixed `AttributeError` from `envvar` code in some Typer usage [[#70](https://github.com/ewels/rich-click/pull/70)]

## Version 1.3.2 (2022-05-16)

- Fix missed indentation issue in subcommand help text with `inspect.cleandoc` [[#67](https://github.com/ewels/rich-click/pull/67)]
- Add support for showing Click / Typer `envvar` environment variables [[#36](https://github.com/ewels/rich-click/issues/36)]

## Version 1.3.1 (2022-05-15)

- Bumped minimum version of `rich` from `10` to `10.7.0` (when `Group` was introduced)
- Refactored CLI's patching functionality to support `from rich_click.cli import patch` [[#53](https://github.com/ewels/rich-click/issues/53)]
- Make `_make_rich_rext` remove text indentations using `inspect.cleandoc` [[#55](https://github.com/ewels/rich-click/issues/55)]
- Import `rich_click` into main namespace for Pylance [[#64](https://github.com/ewels/rich-click/issues/64)]
- Add support of new click `hidden` command parameter [[#62](https://github.com/ewels/rich-click/pull/62)]
- Don't show Typer positional arguments unless `SHOW_ARGUMENTS` is specified [[#59](https://github.com/ewels/rich-click/issues/59)]
- Fix `\f` escape marker for new versions of Click, including in markdown [[#60](https://github.com/ewels/rich-click/issues/60)]
- New config option `STYLE_COMMANDS_TABLE_COLUMN_WIDTH_RATIO` to fix column widths across groups [[#119](https://github.com/ewels/rich-click/issues/119)]

## Version 1.3.0 (2022-03-29)

- Added initial support for [Typer](https://typer.tiangolo.com/) [[#26](https://github.com/ewels/rich-click/pull/26)]
- Mark PEP 561 Compatibility [[#41](https://github.com/ewels/rich-click/pull/41)]
- Distribution now available via MacPorts [[#42](https://github.com/ewels/rich-click/pull/42)]
- Add typing information [[#39](https://github.com/ewels/rich-click/pull/39)]
- Refactor `RichCommand` and `RichGroup` out of `rich_click` [[#38](https://github.com/ewels/rich-click/pull/39)]
- Change metavar overflow to `fold`, so that large numbers of choices flow onto new lines instead of being truncated with an ellipsis [[#33](https://github.com/ewels/rich-click/issues/33)]
- Make metavar separators dim (`[]`,`<>`) (customise with `STYLE_METAVAR_SEPARATOR`)
- Add pre-commit config and a lot more linters (iSort, mypy, Flake8) [[#40](https://github.com/ewels/rich-click/pull/40)]
- Monkey-patch `RichCommand` and `RichGroup` in CLI code for better `rich-click` compatibility with more tools [[#43](https://github.com/ewels/rich-click/pull/43)]
- Parse emoji shortcodes `:partying_face:` [[#51](https://github.com/ewels/rich-click/pull/51)]
- Pushed minimum version of Python up to 3.7, in line with [Click v8.1](https://click.palletsprojects.com/en/8.1.x/changes/#version-8-1-0)
- Fixed bug where `--no-myflag` wasn't showing in the help [[#45](https://github.com/ewels/rich-click/issues/45)]

## Version 1.2.1 (2022-03-02)

- Support the command `short_help` argument [[#28](https://github.com/ewels/rich-click/issues/28)]
- Added `USE_CLICK_SHORT_HELP` global to enable default click shortening of help messages [[#28](https://github.com/ewels/rich-click/issues/28)]
- Avoid `AttributeError` exceptions when using custom exception classes based on click that don't have `ctx` [[#27](https://github.com/ewels/rich-click/issues/27)]
- Fix bug in inverted secondary options [[#31](https://github.com/ewels/rich-click/issues/31)]
- Refactor printing options to handle arbitrary numbers of flags [[#32](https://github.com/ewels/rich-click/issues/32)]

## Version 1.2.0 (2022-02-28)

- New CLI functionality to richifiy via prefix any other tool using click, by @pawamoy [[#13](https://github.com/ewels/rich-click/pull/13)]
- Distribution now available via conda-forge

## Version 1.1.1 (2022-02-28)

Hotfix patch release to remove an accidental `from turtle import st` that crept in due to a pesky VSCode plugin.
Many thanks to [@ashb](httpsd://github.com/ashb) for spotting.

## Version 1.1.0 (2022-02-28)

- Added support for `HEADER_TEXT` and `FOOTER_TEXT` to go before and after help output
- Catch Abort exceptions from `cmd+c` and print nicely using `ABORTED_TEXT`
- Handle missing `click.types._NumberRangeBase` in click 7x [[#16](https://github.com/ewels/rich-click/issues/16)]
- Fix compatibility issue for rich 10.6 (`group` vs `render_group` import) [[#16](https://github.com/ewels/rich-click/issues/16)]
- Require at least click v7.0 (released 2018) [[#16](https://github.com/ewels/rich-click/issues/16)]
- Require at least rich v10 (released March 2021) [[#16](https://github.com/ewels/rich-click/issues/16)]
- Unwrap single newlines in option and group-command help texts [[#23](https://github.com/ewels/rich-click/issues/23)]
- Add click `\b` escape marker functionality into help text rendering [[#24](https://github.com/ewels/rich-click/issues/24)]
- Fix syntax in example in README file by @fridex [[#15](https://github.com/ewels/rich-click/pull/15)]

## Version 1.0.0 (2022-02-18)

- _**Major change:**_ New usage, so that we can avoid having to do monkey patching [[#10](https://github.com/ewels/rich-click/pull/10).]
    - Now use with `import rich_click as click`
- Add ability to create groups of options with separate panels
- Show positional arguments in their own panel by default
- Add config `GROUP_ARGUMENTS_OPTIONS` option to group with options
- Improve handing of metavars, give option to show appended instead of in column
- Add `COLOR_SYSTEM` option to add ability to disable colours
- Add options to customise error message help texts
- Add support for printing errors nicely
- A lot of additional testing and tweaking

## Version 0.3.0 (2022-02-13)

- Add ability to create groups of commands with separate panels
- Add support for rich console markup or Markdown in help texts
- Set default for `MAX_WIDTH` to `None` instead of `100`
- Switch boolean option `SKIP_ARGUMENTS` to `SHOW_ARGUMENTS`
- Improve regular expression for flags like `-bg`
- Use click's string for default value, instead of the value directly
- Show some previously missed metavar types (eg. choice and range options)
- Stripped required-asterisk column from options table if none are required

## Version 0.2.0 (2022-02-10)

- Made most styling decisions configurable
- Added support for more click parameters
    - Showing default values, showing if required, showing if deprecated, epilog
    - Option now hidden if set in click

## Version 0.1.2 (2022-02-10)

- Seems to work fine on Python 3.6, so dropped the requirement down to this instead of Python 3.7

## Version 0.1.1 (2022-02-10)

- Fix a bug in `setup.cfg` that broke installation

## Version 0.1.0 (2022-02-09)

Initial development version of `rich-click`, mostly as a proof of concept.

Supports basic generic functionality for printing help from click commands and groups.

Code was initially written by [@willmcgugan](https://github.com/willmcgugan) for `rich-cli`
and then further developed by [@ewels](http://github.com/ewels/).
