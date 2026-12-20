from __future__ import annotations

from collections.abc import Generator, Iterable
from fnmatch import fnmatch
from typing import (
    TYPE_CHECKING,
    Any,
    ClassVar,
    Generic,
    TypeVar,
)

from click import Context, Parameter

from rich_click._click_types_cache import Command, is_argument, is_command, is_group, is_parameter
from rich_click.rich_help_configuration import ColumnType, CommandColumnType, OptionColumnType
from rich_click.rich_parameter import RichArgument, RichParameter
from rich_click.utils import CommandGroupDict, OptionGroupDict


if TYPE_CHECKING:
    from rich.box import Box
    from rich.console import Console, ConsoleOptions, RenderResult
    from rich.panel import Panel
    from rich.style import StyleType
    from rich.table import Table

    from rich_click.rich_command import RichCommand
    from rich_click.rich_context import RichContext
    from rich_click.rich_help_formatter import RichHelpFormatter


ColT = TypeVar("ColT", bound=ColumnType)
CT = TypeVar("CT", Command, Parameter)
GroupType = TypeVar("GroupType", OptionGroupDict, CommandGroupDict)


class RichPanel(Generic[CT, ColT]):
    """RichPanel base class."""

    panel_class: type[Panel] | None = None
    table_class: type[Table] | None = None
    _highlight: ClassVar[bool] = False
    _object_attr: ClassVar[str] = NotImplemented

    def __init__(
        self,
        name: str,
        *,
        help: str | None = None,
        help_style: StyleType | None = None,
        table_styles: dict[str, Any] | None = None,
        panel_styles: dict[str, Any] | None = None,
        column_types: list[ColT] | None = None,
        inline_help_in_title: bool | None = None,
        title_style: StyleType | None = None,
    ) -> None:
        """Initialize a RichPanel."""
        self.name = name
        self.help = help
        self.help_style = help_style
        self.table_styles = table_styles or {}
        self.panel_styles = panel_styles or {}
        self.column_types = column_types
        self.inline_help_in_title = inline_help_in_title
        self.title_style = title_style
        self._rendered_panel: Panel | None = None

    @property
    def objects(self) -> list[str]:
        if self._object_attr is NotImplemented:
            raise NotImplementedError()
        return getattr(self, self._object_attr)  # type: ignore[no-any-return]

    def add_object(self, o: str) -> None:
        if self._object_attr is NotImplemented:
            raise NotImplementedError()
        getattr(self, self._object_attr).append(o)

    def get_box(self, box: str | Box | None) -> Box | None:
        if box is None:
            return None
        from rich_click.rich_box import get_box

        return get_box(box)

    def to_info_dict(self, ctx: Context) -> dict[str, Any]:
        if self._object_attr is NotImplemented:
            raise NotImplementedError()
        return {
            "name": self.name,
            "type": self.__class__.__name__,
            "help": self.help,
            self._object_attr: [i.name for i in self.get_objects(ctx.command, ctx)],
        }

    @classmethod
    def list_all_objects(cls, ctx: Context) -> list[tuple[str, CT]]:
        """List all objects of the command that this panel type works with."""
        raise NotImplementedError()

    def get_objects(self, command: Command, ctx: Context) -> Generator[CT, None, None]:
        """List the proper names assigned to the panel."""
        raise NotImplementedError()

    def _get_base_table(self, **defaults: Any) -> Table:
        if self.table_class is None:
            from rich.table import Table

            self.table_class = Table

        kw: dict[str, Any] = {
            "highlight": self._highlight,
            "show_header": False,
        }

        kw.update(defaults)
        kw.update(self.table_styles)
        if "box" in kw and kw["box"] is not None:
            kw["box"] = self.get_box(kw.pop("box", None))
        return self.table_class(**kw)

    def get_table(
        self,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> Table:
        """Build the styled table for this panel, without rows.

        The table is built from the panel's table styles and the styles from
        the configuration. Subclasses add columns in
        :meth:`_configure_table`, and rows are added separately by
        :meth:`add_rows`.
        """
        table = self._get_base_table(**self._get_table_styles(formatter))
        self._configure_table(table, command, ctx, formatter)
        return table

    def add_rows(
        self,
        table: Table,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> None:
        """Add the panel's rows to a table constructed by :meth:`get_table`.

        The rows come from :meth:`_get_rows` and the column headers from
        :meth:`_get_headers`. Columns that are empty for every row are
        omitted.
        """
        rows = list(self._get_rows(command, ctx, formatter))
        headers = self._get_headers(formatter)

        filtered = [(h, c) for h, c in zip(headers, zip(*rows)) if any(cell for cell in c)]
        headers = [h for h, _ in filtered]
        rows = [list(row) for row in zip(*[c for _, c in filtered])] if filtered else []

        for row in rows:
            table.add_row(*row)

        for col, header in zip(table.columns, headers):
            col.header = header

    def _get_table_styles(self, formatter: RichHelpFormatter) -> dict[str, Any]:
        """Return the keyword arguments used to build this panel's table."""
        raise NotImplementedError()

    def _configure_table(
        self,
        table: Table,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> None:
        """Add columns to a table built by :meth:`get_table`.

        The default implementation does nothing.
        """

    def _get_rows(
        self,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> Iterable[list[Any]]:
        """Return the rows for this panel, without headers."""
        raise NotImplementedError()

    def _get_headers(self, formatter: RichHelpFormatter) -> list[str]:
        """Return the column headers for this panel."""
        raise NotImplementedError()

    def _get_panel_styles(self, formatter: RichHelpFormatter) -> dict[str, Any]:
        """Return the keyword arguments used to build this panel."""
        raise NotImplementedError()

    def _get_title_style(self, formatter: RichHelpFormatter) -> StyleType:
        """Return the style used for this panel's title."""
        raise NotImplementedError()

    def _get_help_style(self, formatter: RichHelpFormatter) -> StyleType:
        """Return the style used for this panel's help text."""
        raise NotImplementedError()

    def _get_base_panel(self, table: Table, **defaults: Any) -> Panel:
        if self.panel_class is None:
            from rich_click.rich_help_rendering import RichClickRichPanel

            self.panel_class = RichClickRichPanel
        kw = defaults
        kw.update(self.panel_styles)
        if "box" in kw:
            if kw["box"] is None:
                kw.pop("box")
                kw["box"] = self.get_box("SIMPLE")
            else:
                kw["box"] = self.get_box(kw.pop("box", None))

        return self.panel_class(table, **kw)

    def render(
        self,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> Panel:
        """Build the table, add its rows, and wrap everything in a panel.

        The result is cached on the panel object, so the panel itself can be
        passed to Rich's rendering APIs afterwards (see
        :meth:`__rich_console__`).
        """
        from rich.containers import Renderables
        from rich.text import Text

        from rich_click.rich_help_rendering import RichClickRichPanel

        table = self.get_table(command, ctx, formatter)
        self.add_rows(table, command, ctx, formatter)
        inner: Any = table

        p_styles = self._get_panel_styles(formatter)
        if self.panel_class is None or issubclass(self.panel_class, RichClickRichPanel):
            p_styles["title_padding"] = formatter.config.panel_title_padding

        title_style = self._get_title_style(formatter)
        title = formatter.config.panel_title_string.format(self.name)

        if self.help:
            help_style = self._get_help_style(formatter)
            inline_help_in_title = (
                formatter.config.panel_inline_help_in_title
                if self.inline_help_in_title is None
                else self.inline_help_in_title
            )

            if inline_help_in_title:
                p_styles["title"] = Text("", overflow="ellipsis").join(
                    [
                        Text(title, style=title_style),
                        Text(formatter.config.panel_inline_help_delimiter),
                        Text(self.help, style=help_style),
                    ]
                )
            else:
                p_styles["title"] = Text(title, style=title_style)
                inner = Renderables([formatter.rich_text(self.help, style=help_style), inner])
        else:
            p_styles["title"] = Text(title, style=title_style)
        panel = self._get_base_panel(inner, **p_styles)
        self._rendered_panel = panel
        return panel

    def __rich_console__(self, console: Console, options: ConsoleOptions) -> RenderResult:
        """Render the last panel built by :meth:`render`.

        This makes a ``RichPanel`` directly usable with Rich APIs such as
        ``console.print()`` and ``Live`` once :meth:`render` has been called.
        """
        if self._rendered_panel is None:
            raise RuntimeError(
                "RichPanel has not been rendered yet; call render(command, ctx, formatter) before printing it."
            )
        yield self._rendered_panel

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} {self.name}>"


class RichOptionPanel(RichPanel[Parameter, OptionColumnType]):
    """Panel of options and arguments in the help output."""

    _highlight: ClassVar[bool] = True
    _object_attr: ClassVar[str] = "options"

    def __init__(
        self,
        name: str,
        options: list[str] | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize a RichOptionPanel."""
        super().__init__(name, **kwargs)
        self.options = options or []

    @classmethod
    def list_all_objects(cls, ctx: Context) -> list[tuple[str, Parameter]]:
        return [
            (i.opts[0] if getattr(i, "flag_value", None) and i.opts else i.name or "", i)
            for i in ctx.command.get_params(ctx)
        ]

    def get_objects(self, command: Command, ctx: Context) -> Generator[Parameter, None, None]:
        """List the objects assigned to the panel."""
        for opt in self.options:
            # Get the param
            for param in command.get_params(ctx):
                if any([opt in [*param.opts, param.name]]):
                    break
            # Skip if option is not listed in this group
            else:
                continue
            yield param

    def _get_table_styles(self, formatter: RichHelpFormatter) -> dict[str, Any]:
        return {
            "show_lines": formatter.config.style_options_table_show_lines,
            "leading": formatter.config.style_options_table_leading,
            "box": formatter.config.style_options_table_box,
            "border_style": formatter.config.style_options_table_border_style,
            "row_styles": formatter.config.style_options_table_row_styles,
            "pad_edge": formatter.config.style_options_table_pad_edge,
            "padding": formatter.config.style_options_table_padding,
            "expand": formatter.config.style_options_table_expand,
        }

    def _get_rows(
        self,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> list[list[Any]]:
        from rich_click.rich_help_rendering import get_parameter_rich_table_row

        rows = []
        for param in self.get_objects(command, ctx):
            cols = (
                param.get_rich_table_row(ctx, formatter, self)
                if isinstance(param, RichParameter)
                else get_parameter_rich_table_row(param, ctx, formatter, self)  # type: ignore[arg-type]
            )
            rows.append(cols)
        return rows

    def _get_headers(self, formatter: RichHelpFormatter) -> list[str]:
        return [i.replace("_", " ").title() for i in formatter.config.options_table_column_types]

    def _get_panel_styles(self, formatter: RichHelpFormatter) -> dict[str, Any]:
        return {
            "border_style": formatter.config.style_options_panel_border,
            "title_align": formatter.config.align_options_panel,
            "box": formatter.config.style_options_panel_box,
            "padding": formatter.config.style_options_panel_padding,
            "style": formatter.config.style_options_panel_style,
        }

    def _get_title_style(self, formatter: RichHelpFormatter) -> StyleType:
        if self.title_style is None:
            return formatter.config.style_options_panel_title_style
        return self.title_style

    def _get_help_style(self, formatter: RichHelpFormatter) -> StyleType:
        if self.help_style is None:
            return formatter.config.style_options_panel_help_style
        return self.help_style


class RichCommandPanel(RichPanel[Command, CommandColumnType]):
    """Panel of subcommands in the help output."""

    _object_attr: ClassVar[str] = "commands"

    def __init__(
        self,
        name: str,
        commands: list[str] | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize a RichCommandPanel."""
        super().__init__(name, **kwargs)
        self.commands = commands or []

    @classmethod
    def list_all_objects(cls, ctx: Context) -> list[tuple[str, Command]]:
        if not is_group(ctx.command):
            return []
        commands = []
        for cmd_name in ctx.command.list_commands(ctx):
            cmd = ctx.command.get_command(ctx, cmd_name)
            if cmd is not None:
                commands.append((cmd_name, cmd))
        return commands

    def get_objects(self, command: Command, ctx: Context) -> Generator[Command, None, None]:
        """List the objects assigned to the panel."""
        if not is_group(command):
            return

        commands_list = command.list_commands(ctx)
        callback_names = {c.callback.__name__: c for c in command.commands.values() if c.callback is not None}

        for cmd_name in self.commands:
            if cmd_name in commands_list:
                yield command.get_command(ctx, cmd_name)  # type: ignore[misc]
            elif cmd_name in callback_names:
                yield callback_names[cmd_name]
            else:
                continue

    def _configure_table(
        self,
        table: Table,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> None:
        # Define formatting in first column, as commands don't match highlighter regex
        # and set column ratio for first and second column, if a ratio has been set
        if formatter.config.style_commands_table_column_width_ratio is None:
            table_column_width_ratio: tuple[None, None] | tuple[int, int] = (None, None)
        else:
            table_column_width_ratio = formatter.config.style_commands_table_column_width_ratio

        # TODO
        # columns = self.columns or formatter.config.commands_table_column_types

        table.add_column(style=formatter.config.style_command, no_wrap=True, ratio=table_column_width_ratio[0])
        table.add_column(
            no_wrap=False,
            ratio=table_column_width_ratio[1],
        )

    def _get_table_styles(self, formatter: RichHelpFormatter) -> dict[str, Any]:
        return {
            "show_lines": formatter.config.style_commands_table_show_lines,
            "leading": formatter.config.style_commands_table_leading,
            "box": formatter.config.style_commands_table_box,
            "border_style": formatter.config.style_commands_table_border_style,
            "row_styles": formatter.config.style_commands_table_row_styles,
            "pad_edge": formatter.config.style_commands_table_pad_edge,
            "padding": formatter.config.style_commands_table_padding,
            "expand": formatter.config.style_commands_table_expand,
        }

    def _get_rows(
        self,
        command: RichCommand,
        ctx: RichContext,
        formatter: RichHelpFormatter,
    ) -> list[list[Any]]:
        from rich_click.rich_command import RichCommandMixin
        from rich_click.rich_help_rendering import get_command_rich_table_row

        rows = []
        for cmd in self.get_objects(command, ctx):
            cols = (
                cmd.get_rich_table_row(ctx, formatter, self)
                if isinstance(cmd, RichCommandMixin)
                else get_command_rich_table_row(cmd, ctx, formatter, self)
            )
            rows.append(cols)
        return rows

    def _get_headers(self, formatter: RichHelpFormatter) -> list[str]:
        return [i.replace("_", " ").title() for i in formatter.config.commands_table_column_types]

    def _get_panel_styles(self, formatter: RichHelpFormatter) -> dict[str, Any]:
        return {
            "border_style": formatter.config.style_commands_panel_border,
            "title_align": formatter.config.align_commands_panel,
            "box": formatter.config.style_commands_panel_box,
            "padding": formatter.config.style_commands_panel_padding,
            "style": formatter.config.style_commands_panel_style,
        }

    def _get_title_style(self, formatter: RichHelpFormatter) -> StyleType:
        if self.title_style is None:
            return formatter.config.style_commands_panel_title_style
        return self.title_style

    def _get_help_style(self, formatter: RichHelpFormatter) -> StyleType:
        if self.help_style is None:
            return formatter.config.style_commands_panel_help_style
        return self.help_style


# Using config to define panels is silently deprecated.
# We do not intend on removing this for a very long time, possibly ever.


def _resolve_panels_from_config(
    ctx: RichContext,
    formatter: RichHelpFormatter,
    groups: dict[str, list[GroupType]],
    panel_cls: type[RichPanel[CT, ColT]],
) -> list[RichPanel[CT, ColT]]:
    """Logic for resolving the groups."""
    # Step 1: get valid name(s) for the command currently being executed
    assert panel_cls._object_attr is not NotImplemented, "RichPanel must have a defined _object_attr"

    cmd_name = ctx.command.name if ctx.command.name is not None else ctx.command_path
    _ctx: RichContext = ctx
    while _ctx.parent is not None:
        _ctx = _ctx.parent  # type: ignore[assignment]
        cmd_name = f"{_ctx.command.name} {cmd_name}"
    # 'command_path' is sometimes the file name, e.g. hello.py.
    # We also want to make sure that the actual command name is supported as well.
    if cmd_name != ctx.command_path:
        paths = [cmd_name, ctx.command_path]
    else:
        paths = [cmd_name]
    # Also handle 'python -m foo' when the user specifies a key of 'foo':
    if ctx.command_path.startswith("python -m "):
        extra = ctx.command_path.replace("python -m ", "", 1)
        paths.append(extra)
    final_groups_list: list[GroupType] = []

    # Step 2: Match currently executing command to keys
    # Assign wildcards, but make sure we do not overwrite anything already defined.
    for mtch in reversed(sorted([_ for _ in groups if any(fnmatch(_path, _) for _path in paths)])):
        wildcard_option_groups = groups[mtch]
        for grp in wildcard_option_groups:
            grp = grp.copy()
            opts: list[str] = grp.get(panel_cls._object_attr, [])  # type: ignore[assignment]
            traversed = []
            for opt in grp.get(panel_cls._object_attr, []):  # type: ignore[attr-defined]
                if grp.get("deduplicate", True) and opt in [
                    _opt
                    for _grp in final_groups_list
                    for _opt in _grp.get(panel_cls._object_attr, [])  # type: ignore[attr-defined]
                ]:
                    opts.remove(opt)
                traversed.append(opt)
            grp[panel_cls._object_attr] = opts  # type: ignore[literal-required]
            grp.pop("deduplicate", None)
            final_groups_list.append(grp)

    return [panel_cls(**grp) for grp in final_groups_list]  # type: ignore[misc,arg-type]


def construct_panels(
    command: RichCommand,
    ctx: RichContext,
    formatter: RichHelpFormatter,
) -> list[RichPanel[Any, Any]]:
    """Construct panels from the command as well as from the old groups config."""
    _show_arguments = formatter.config.show_arguments

    # If only an options or a commands panel is defined,
    # then we respect intra-type sort order but not inter-type sort order.
    defined_commands = False
    defined_options = False
    # Handling ordering is tricky with the "groups" feature.
    # it's safest to flag and treat specially.
    using_groups_feat = False

    # Start with list of panels already defined.
    defined_panels: dict[tuple[str, str], RichPanel[Any, Any]] = {}

    for p in command.panels:
        defined_panels[(p._object_attr, p.name)] = p
        if p._object_attr == "options":
            defined_options = True
        elif p._object_attr == "commands":
            defined_commands = True

    if formatter.config.option_groups:
        option_groups_from_config = _resolve_panels_from_config(
            ctx, formatter, formatter.config.option_groups, formatter.option_panel_class
        )
        if option_groups_from_config:
            defined_panels.update({(p._object_attr, p.name): p for p in option_groups_from_config})
            using_groups_feat = True

    if is_group(command):
        if formatter.config.command_groups:
            command_groups_from_config = _resolve_panels_from_config(
                ctx, formatter, formatter.config.command_groups, formatter.command_panel_class
            )
            if command_groups_from_config:
                defined_panels.update({(p._object_attr, p.name): p for p in command_groups_from_config})
                using_groups_feat = True

    # Separate out default panels because we need to sort them properly later.
    # We will reversed() through this so order is flipped.
    # Also-- we have to decouple name from obj because commands can have different names
    # than their mappings to a Group.
    new_panels: dict[tuple[str, str], list[str]] = {}
    pre_default_panels: dict[tuple[str, str], list[str]] = {}
    post_default_panels: dict[tuple[str, str], list[str]]
    if is_group(command):
        if formatter.config.commands_before_options:
            if defined_commands != defined_options or using_groups_feat:
                pre_default_panels = {
                    ("commands", formatter.config.commands_panel_title): [],
                }
                post_default_panels = {
                    ("options", formatter.config.arguments_panel_title): [],
                    ("options", formatter.config.options_panel_title): [],
                }
            else:
                post_default_panels = {
                    ("commands", formatter.config.commands_panel_title): [],
                    ("options", formatter.config.arguments_panel_title): [],
                    ("options", formatter.config.options_panel_title): [],
                }
        else:
            if defined_commands != defined_options or using_groups_feat:
                pre_default_panels = {
                    ("options", formatter.config.arguments_panel_title): [],
                    ("options", formatter.config.options_panel_title): [],
                }
                post_default_panels = {
                    ("commands", formatter.config.commands_panel_title): [],
                }
            else:
                post_default_panels = {
                    ("options", formatter.config.arguments_panel_title): [],
                    ("options", formatter.config.options_panel_title): [],
                    ("commands", formatter.config.commands_panel_title): [],
                }
    else:
        post_default_panels = {
            ("options", formatter.config.arguments_panel_title): [],
            ("options", formatter.config.options_panel_title): [],
        }

    if ("commands", formatter.config.commands_panel_title) in defined_panels:
        pre_default_panels.pop(("commands", formatter.config.commands_panel_title), None)
        post_default_panels.pop(("commands", formatter.config.commands_panel_title), None)

    if ("options", formatter.config.options_panel_title) in defined_panels:
        pre_default_panels.pop(("options", formatter.config.options_panel_title), None)
        post_default_panels.pop(("options", formatter.config.options_panel_title), None)

    if ("options", formatter.config.arguments_panel_title) in defined_panels:
        pre_default_panels.pop(("options", formatter.config.arguments_panel_title), None)
        post_default_panels.pop(("options", formatter.config.arguments_panel_title), None)

    # Go through objects to see whether they are assigned.
    # Need to do tuples because commands and options can have same name.
    assigned_objects: dict[tuple[str, str], set[str]] = {}
    for p in defined_panels.values():
        for o in p.objects:
            assigned_objects.setdefault((p._object_attr, o), set())
            assigned_objects[(p._object_attr, o)].add(p.name)

    if ("options", formatter.config.arguments_panel_title) in defined_panels:
        _show_arguments = True

    objs: list[tuple[str, str, Parameter | Command]] = [
        ("options", name, o) for name, o in formatter.option_panel_class.list_all_objects(ctx)
    ]
    if is_group(command):
        objs.extend([("commands", name, o) for name, o in formatter.command_panel_class.list_all_objects(ctx)])

    from rich_click.rich_command import RichGroupMixin

    # Here we are interested in:
    # 1. assigning objs based on panel=...
    # 2. getting unassigned objs
    for typ, name, obj in objs:
        if TYPE_CHECKING:
            assert isinstance(obj.name, str)
        if getattr(obj, "hidden", False):
            continue
        names = {name, obj.name}
        if is_parameter(obj):
            names.update(obj.opts)
        elif is_command(obj) and obj.callback is not None:
            names.add(obj.callback.__name__)
        assigned_to = set()
        for n in names:
            _assigned_panels = assigned_objects.get((typ, n), set())
            for ap in _assigned_panels:
                assigned_to.add((typ, ap))
        assigned = bool(assigned_to)
        inferred = False
        panel_list: list[str] = []
        if hasattr(obj, "panel"):
            if isinstance(obj.panel, str):
                panel_list = [obj.panel]
            elif obj.panel is None:
                if assigned:
                    continue
            else:
                panel_list = obj.panel
        elif typ == "commands" and isinstance(command, RichGroupMixin):
            _p = command._panel_command_mapping.get(name)
            if _p:
                panel_list.extend(_p)
        if not panel_list:
            inferred = True
            if typ == "options":
                if not formatter.config.group_arguments_options and is_argument(obj):
                    if _show_arguments is not False:
                        panel_list = [formatter.config.arguments_panel_title]
                    else:
                        panel_list = []
                else:
                    panel_list = [formatter.config.options_panel_title]
            elif typ == "commands":
                panel_list = [formatter.config.commands_panel_title]
            else:
                panel_list = []
        for panel_name in panel_list:
            # Ensure we don't reassign if already assigned.
            if (typ, panel_name) not in assigned_to:
                if (typ, panel_name) in defined_panels:
                    defined_panels[(typ, panel_name)].add_object(name)
                elif assigned:
                    pass
                elif (typ, panel_name) in pre_default_panels:
                    pre_default_panels[(typ, panel_name)].append(name)
                elif (typ, panel_name) in post_default_panels:
                    post_default_panels[(typ, panel_name)].append(name)
                else:
                    new_panels.setdefault((typ, panel_name), []).append(name)
            if (
                _show_arguments is None
                and panel_name == formatter.config.arguments_panel_title
                and isinstance(obj, RichArgument)
                and (not inferred or obj.help is not None)
            ):
                _show_arguments = True

    if not _show_arguments:
        pre_default_panels.pop(("options", formatter.config.arguments_panel_title), None)
        post_default_panels.pop(("options", formatter.config.arguments_panel_title), None)

    final_panels: list[RichPanel[Any, Any]] = []

    def add_panels_from(
        mappings: list[dict[tuple[str, str], list[str]] | dict[tuple[str, str], RichPanel[Any, Any]]],
        type_filter: str | None = None,
    ) -> None:
        for d in mappings:
            for (typ, panel_name), obj_list in d.items():
                if type_filter is not None and typ != type_filter:
                    continue
                cls: type[RichPanel[Any, Any]]
                if typ == "options":
                    cls = formatter.option_panel_class
                elif typ == "commands":
                    cls = formatter.command_panel_class
                else:
                    continue
                panel: RichPanel[Any, Any]
                if isinstance(obj_list, RichPanel):
                    panel = obj_list
                elif (typ, panel_name) not in defined_panels:
                    panel = cls(panel_name)
                    setattr(panel, panel._object_attr, [i for i in obj_list])
                else:
                    panel = defined_panels[(typ, panel_name)]
                    for _obj in obj_list:
                        panel.add_object(_obj)
                final_panels.append(panel)

    if formatter.config.default_panels_first:
        add_panels_from([pre_default_panels], "options")
        add_panels_from([defined_panels, new_panels], "options")
        add_panels_from([pre_default_panels, post_default_panels], "commands")
        add_panels_from([defined_panels, new_panels], "commands")
    else:
        add_panels_from([pre_default_panels, defined_panels, new_panels, post_default_panels])

    return final_panels
