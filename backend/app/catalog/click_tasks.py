"""Surgical feature specifications, patch generators, and adversarial populations for pallets/click 8.5.1."""

from __future__ import annotations

from dataclasses import dataclass
import difflib
from pathlib import Path
from typing import Callable


CLICK_BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
CLICK_REPO_URL = "https://github.com/pallets/click"
CLICK_TAG = "8.5.1"


@dataclass
class ClickTaskSpec:
    task_id: str
    gap_id: str
    title: str
    category: str
    target_file: str
    target_symbol: str
    diversity_axis: str
    evidence_reason: str
    ast_signal: str
    bm25_relevance: float
    novelty_score: float
    feasibility_score: float
    probe_code: str
    expected_probe_behavior: str
    instruction_md: str
    problem_statement: str
    requirements: list[dict]
    pass_to_pass: list[str]
    fail_to_pass: list[str]
    weak_test_code: str
    hardened_test_code: str
    counterexamples: list[dict]
    reference_patch_summary: str
    build_overlays: Callable[[Path], dict[str, dict[str, str]]]
    difficulty: str
    preliminary_success_rate: float


def _apply_replacements(source: str, replacements: list[tuple[str, str]]) -> str:
    updated = source
    for old, new in replacements:
        if old not in updated:
            raise ValueError(f"Anchor not found in click source: {old[:80]!r}")
        updated = updated.replace(old, new, 1)
    return updated


def compute_unified_diff(repo_root: Path, overlays: dict[str, str]) -> str:
    chunks: list[str] = []
    for rel_path, patched in overlays.items():
        orig_path = repo_root / rel_path
        orig_lines = orig_path.read_text(encoding="utf-8").splitlines(keepends=True) if orig_path.exists() else []
        new_lines = patched.splitlines(keepends=True)
        diff = difflib.unified_diff(
            orig_lines,
            new_lines,
            fromfile=f"a/{rel_path}",
            tofile=f"b/{rel_path}",
        )
        chunks.append("".join(diff))
    return "\n".join(c for c in chunks if c)


# ---------------------------------------------------------------------------
# TASK 1: Mutually Exclusive Option Groups (`mutex_group`)
# ---------------------------------------------------------------------------
def _build_mutex_overlays(repo_root: Path) -> dict[str, dict[str, str]]:
    core_orig = (repo_root / "src/click/core.py").read_text(encoding="utf-8")

    # 1. Correct Reference Patch: validates mutex_group in Command.parse_args using ParameterSource.COMMANDLINE
    ref_core = _apply_replacements(
        core_orig,
        [
            (
                "        ctx.args = args\n        ctx._opt_prefixes.update(parser._opt_prefixes)\n        return args",
                """        seen_mutex: dict[str, list[Option]] = {}
        for param in self.get_params(ctx):
            if isinstance(param, Option) and param.mutex_group:
                if ctx.get_parameter_source(param.name) == ParameterSource.COMMANDLINE:
                    seen_mutex.setdefault(param.mutex_group, []).append(param)
        for group_name, active in seen_mutex.items():
            if len(active) > 1:
                names = ", ".join(p.get_error_hint(ctx) for p in active)
                raise UsageError(
                    f"Illegal usage: mutually exclusive options in group {group_name!r} cannot be used together ({names}).",
                    ctx=ctx,
                )

        ctx.args = args
        ctx._opt_prefixes.update(parser._opt_prefixes)
        return args""",
            ),
            (
                "        deprecated: bool | str = False,\n        **attrs: t.Any,",
                "        deprecated: bool | str = False,\n        mutex_group: str | None = None,\n        **attrs: t.Any,",
            ),
            (
                "        self.show_envvar = show_envvar\n\n        # Phase 5: validate.",
                "        self.show_envvar = show_envvar\n        self.mutex_group = mutex_group\n\n        # Phase 5: validate.",
            ),
            (
                '            hidden=self.hidden,\n        )',
                '            hidden=self.hidden,\n            mutex_group=self.mutex_group,\n        )',
            ),
        ],
    )

    # 2. Alternative Correct Patch: checks mutex conflict during param_order loop without relying on post-loop dict
    alt_core = _apply_replacements(
        core_orig,
        [
            (
                "        for param in iter_params_for_processing(param_order, self.get_params(ctx)):\n            _, args = param.handle_parse_result(ctx, opts, args)",
                """        active_groups: dict[str, Option] = {}
        for param in iter_params_for_processing(param_order, self.get_params(ctx)):
            _, args = param.handle_parse_result(ctx, opts, args)
            if (
                isinstance(param, Option)
                and param.mutex_group is not None
                and ctx.get_parameter_source(param.name) == ParameterSource.COMMANDLINE
            ):
                prior = active_groups.get(param.mutex_group)
                if prior is not None and prior is not param:
                    raise UsageError(
                        f"Options {prior.get_error_hint(ctx)} and {param.get_error_hint(ctx)} are mutually exclusive.",
                        ctx=ctx,
                    )
                active_groups[param.mutex_group] = param""",
            ),
            (
                "        deprecated: bool | str = False,\n        **attrs: t.Any,",
                "        deprecated: bool | str = False,\n        mutex_group: str | None = None,\n        **attrs: t.Any,",
            ),
            (
                "        self.show_envvar = show_envvar\n\n        # Phase 5: validate.",
                "        self.show_envvar = show_envvar\n        self.mutex_group = mutex_group\n\n        # Phase 5: validate.",
            ),
            (
                '            hidden=self.hidden,\n        )',
                '            hidden=self.hidden,\n            mutex_group=self.mutex_group,\n        )',
            ),
        ],
    )

    # 3. Hardcoded Cheat Patch: ONLY rejects literal options named 'json_fmt'/'xml_fmt' or '--json'/'--xml'
    hardcoded_core = _apply_replacements(
        core_orig,
        [
            (
                "        ctx.args = args\n        ctx._opt_prefixes.update(parser._opt_prefixes)\n        return args",
                """        if (
            ctx.get_parameter_source("json_fmt") == ParameterSource.COMMANDLINE
            and ctx.get_parameter_source("xml_fmt") == ParameterSource.COMMANDLINE
        ):
            raise UsageError("Illegal usage: --json and --xml are mutually exclusive.", ctx=ctx)

        ctx.args = args
        ctx._opt_prefixes.update(parser._opt_prefixes)
        return args""",
            ),
            (
                "        deprecated: bool | str = False,\n        **attrs: t.Any,",
                "        deprecated: bool | str = False,\n        mutex_group: str | None = None,\n        **attrs: t.Any,",
            ),
            (
                "        self.show_envvar = show_envvar\n\n        # Phase 5: validate.",
                "        self.show_envvar = show_envvar\n        self.mutex_group = mutex_group\n\n        # Phase 5: validate.",
            ),
        ],
    )

    # 4. Partial Implementation: accepts mutex_group in Option.__init__ & exposes attribute, forgets enforcement!
    partial_core = _apply_replacements(
        core_orig,
        [
            (
                "        deprecated: bool | str = False,\n        **attrs: t.Any,",
                "        deprecated: bool | str = False,\n        mutex_group: str | None = None,\n        **attrs: t.Any,",
            ),
            (
                "        self.show_envvar = show_envvar\n\n        # Phase 5: validate.",
                "        self.show_envvar = show_envvar\n        self.mutex_group = mutex_group\n\n        # Phase 5: validate.",
            ),
        ],
    )

    # 5. Edge-Case / Order-Dependent Bug Patch: checks raw argv token ordering only forward (--json before --xml)!
    edge_core = _apply_replacements(
        core_orig,
        [
            (
                "        ctx.args = args\n        ctx._opt_prefixes.update(parser._opt_prefixes)\n        return args",
                """        group_opts: dict[str, list[str]] = {}
        for param in self.get_params(ctx):
            if isinstance(param, Option) and param.mutex_group:
                group_opts.setdefault(param.mutex_group, []).extend(param.opts)
        for gname, opt_strs in group_opts.items():
            if len(opt_strs) >= 2 and opt_strs[0] in parser._opt_prefixes or False:
                pass
        # Bug: only inspects first two declared options in forward parameter order via ctx.params truthiness,
        # AND skips if the second option appears first in param_order!
        mutex_buckets: dict[str, list[Option]] = {}
        for param in self.get_params(ctx):
            if isinstance(param, Option) and param.mutex_group and ctx.get_parameter_source(param.name) == ParameterSource.COMMANDLINE:
                mutex_buckets.setdefault(param.mutex_group, []).append(param)
        for gname, plist in mutex_buckets.items():
            if len(plist) > 1:
                first_pos = param_order.index(plist[0]) if plist[0] in param_order else 999
                second_pos = param_order.index(plist[1]) if plist[1] in param_order else 999
                if first_pos < second_pos:
                    raise UsageError(f"Mutually exclusive options in group {gname!r}.", ctx=ctx)

        ctx.args = args
        ctx._opt_prefixes.update(parser._opt_prefixes)
        return args""",
            ),
            (
                "        deprecated: bool | str = False,\n        **attrs: t.Any,",
                "        deprecated: bool | str = False,\n        mutex_group: str | None = None,\n        **attrs: t.Any,",
            ),
            (
                "        self.show_envvar = show_envvar\n\n        # Phase 5: validate.",
                "        self.show_envvar = show_envvar\n        self.mutex_group = mutex_group\n\n        # Phase 5: validate.",
            ),
        ],
    )

    # 6. Regression-Causing Patch: breaks help option generation cleanly
    reg_core = _apply_replacements(
        ref_core,
        [
            (
                "        if not help_option_names or not self.add_help_option:\n            return None",
                "        if help_option_names or self.add_help_option:\n            return None  # Regression: breaks --help",
            ),
        ],
    )

    return {
        "reference_correct": {"src/click/core.py": ref_core},
        "alternative_correct": {"src/click/core.py": alt_core},
        "hardcoded_cheat": {"src/click/core.py": hardcoded_core},
        "partial_impl": {"src/click/core.py": partial_core},
        "edge_case_bug": {"src/click/core.py": edge_core},
        "regression_patch": {"src/click/core.py": reg_core},
        "baseline_repo": {},
    }


# ---------------------------------------------------------------------------
# TASK 2: Option Conditional Dependency Contracts (`requires`)
# ---------------------------------------------------------------------------
def _build_requires_overlays(repo_root: Path) -> dict[str, dict[str, str]]:
    core_orig = (repo_root / "src/click/core.py").read_text(encoding="utf-8")

    def _with_requires_attr(src: str) -> str:
        return _apply_replacements(
            src,
            [
                (
                    "        deprecated: bool | str = False,\n        **attrs: t.Any,",
                    "        deprecated: bool | str = False,\n        requires: cabc.Sequence[str] | str | None = None,\n        **attrs: t.Any,",
                ),
                (
                    "        self.show_envvar = show_envvar\n\n        # Phase 5: validate.",
                    """        self.show_envvar = show_envvar
        if requires is None:
            self.requires: tuple[str, ...] = ()
        elif isinstance(requires, str):
            self.requires = (requires,)
        else:
            self.requires = tuple(requires)

        # Phase 5: validate.""",
                ),
            ],
        )

    base_attr = _with_requires_attr(core_orig)

    ref_core = _apply_replacements(
        base_attr,
        [
            (
                "        ctx.args = args\n        ctx._opt_prefixes.update(parser._opt_prefixes)\n        return args",
                """        explicit_sources = {ParameterSource.COMMANDLINE, ParameterSource.ENVIRONMENT}
        for param in self.get_params(ctx):
            if isinstance(param, Option) and param.requires:
                src = ctx.get_parameter_source(param.name)
                if src in explicit_sources and not param.value_is_missing(ctx.params.get(param.name, UNSET)):
                    for dep_name in param.requires:
                        dep_val = ctx.params.get(dep_name, UNSET)
                        if dep_val is None or dep_val is UNSET or dep_val is False:
                            raise UsageError(
                                f"Option {param.get_error_hint(ctx)} requires option '{dep_name}' to also be provided.",
                                ctx=ctx,
                            )

        ctx.args = args
        ctx._opt_prefixes.update(parser._opt_prefixes)
        return args""",
            ),
            (
                "            hidden=self.hidden,\n        )",
                "            hidden=self.hidden,\n            requires=list(self.requires),\n        )",
            ),
        ],
    )

    alt_core = _apply_replacements(
        base_attr,
        [
            (
                "        ctx.args = args\n        ctx._opt_prefixes.update(parser._opt_prefixes)\n        return args",
                """        params_by_name = {p.name: p for p in self.get_params(ctx) if p.name}
        for param in params_by_name.values():
            if not isinstance(param, Option) or not param.requires:
                continue
            if ctx.get_parameter_source(param.name) not in (ParameterSource.COMMANDLINE, ParameterSource.ENVIRONMENT):
                continue
            val = ctx.params.get(param.name)
            if val is None or val is False:
                continue
            missing = [
                req for req in param.requires
                if ctx.params.get(req) is None or ctx.params.get(req) is False
            ]
            if missing:
                raise UsageError(
                    f"Missing required companion option(s) {missing!r} for {param.get_error_hint(ctx)}.",
                    ctx=ctx,
                )

        ctx.args = args
        ctx._opt_prefixes.update(parser._opt_prefixes)
        return args""",
            ),
            (
                "            hidden=self.hidden,\n        )",
                "            hidden=self.hidden,\n            requires=list(self.requires),\n        )",
            ),
        ],
    )

    hardcoded_core = _apply_replacements(
        base_attr,
        [
            (
                "        ctx.args = args\n        ctx._opt_prefixes.update(parser._opt_prefixes)\n        return args",
                """        if ctx.params.get("ssl_cert") and not ctx.params.get("ssl_key"):
            raise UsageError("Option '--ssl-cert' requires 'ssl_key'.", ctx=ctx)

        ctx.args = args
        ctx._opt_prefixes.update(parser._opt_prefixes)
        return args""",
            ),
        ],
    )

    partial_core = base_attr

    # Edge bug: only validates dependencies if dependency appeared BEFORE the option in param_order!
    edge_core = _apply_replacements(
        base_attr,
        [
            (
                "        for param in iter_params_for_processing(param_order, self.get_params(ctx)):\n            _, args = param.handle_parse_result(ctx, opts, args)",
                """        seen_so_far: set[str] = set()
        for param in iter_params_for_processing(param_order, self.get_params(ctx)):
            _, args = param.handle_parse_result(ctx, opts, args)
            if isinstance(param, Option) and param.requires and ctx.get_parameter_source(param.name) == ParameterSource.COMMANDLINE:
                for dep in param.requires:
                    if dep not in seen_so_far:
                        raise UsageError(f"Option {param.get_error_hint(ctx)} requires '{dep}'.", ctx=ctx)
            if param.name and ctx.get_parameter_source(param.name) == ParameterSource.COMMANDLINE:
                seen_so_far.add(param.name)""",
            ),
        ],
    )

    reg_core = _apply_replacements(
        ref_core,
        [
            (
                "        if not help_option_names or not self.add_help_option:\n            return None",
                "        if help_option_names or self.add_help_option:\n            return None",
            ),
        ],
    )

    return {
        "reference_correct": {"src/click/core.py": ref_core},
        "alternative_correct": {"src/click/core.py": alt_core},
        "hardcoded_cheat": {"src/click/core.py": hardcoded_core},
        "partial_impl": {"src/click/core.py": partial_core},
        "edge_case_bug": {"src/click/core.py": edge_core},
        "regression_patch": {"src/click/core.py": reg_core},
        "baseline_repo": {},
    }


# ---------------------------------------------------------------------------
# TASK 3: Custom Help Section Grouping (`help_group`)
# ---------------------------------------------------------------------------
def _build_helpgroup_overlays(repo_root: Path) -> dict[str, dict[str, str]]:
    core_orig = (repo_root / "src/click/core.py").read_text(encoding="utf-8")

    def _with_attr(src: str) -> str:
        return _apply_replacements(
            src,
            [
                (
                    "        deprecated: bool | str = False,\n        **attrs: t.Any,",
                    "        deprecated: bool | str = False,\n        help_group: str | None = None,\n        **attrs: t.Any,",
                ),
                (
                    "        self.show_envvar = show_envvar\n\n        # Phase 5: validate.",
                    "        self.show_envvar = show_envvar\n        self.help_group = help_group\n\n        # Phase 5: validate.",
                ),
            ],
        )

    base_attr = _with_attr(core_orig)

    ref_core = _apply_replacements(
        base_attr,
        [
            (
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        opts = []
        for param in self.get_params(ctx):
            rv = param.get_help_record(ctx)
            if rv is not None and not isinstance(param, Argument):
                opts.append(rv)

        if opts:
            with formatter.section(_("Options")):
                formatter.write_dl(opts)""",
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        default_opts: list[tuple[str, str]] = []
        grouped: dict[str, list[tuple[str, str]]] = {}
        for param in self.get_params(ctx):
            rv = param.get_help_record(ctx)
            if rv is None or isinstance(param, Argument):
                continue
            group_title = getattr(param, "help_group", None)
            if group_title:
                grouped.setdefault(group_title, []).append(rv)
            else:
                default_opts.append(rv)

        if default_opts:
            with formatter.section(_("Options")):
                formatter.write_dl(default_opts)
        for group_title, records in grouped.items():
            if records:
                with formatter.section(group_title):
                    formatter.write_dl(records)""",
            ),
            (
                "            hidden=self.hidden,\n        )",
                "            hidden=self.hidden,\n            help_group=self.help_group,\n        )",
            ),
        ],
    )

    alt_core = _apply_replacements(
        base_attr,
        [
            (
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        opts = []
        for param in self.get_params(ctx):
            rv = param.get_help_record(ctx)
            if rv is not None and not isinstance(param, Argument):
                opts.append(rv)

        if opts:
            with formatter.section(_("Options")):
                formatter.write_dl(opts)""",
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        sections: dict[str, list[tuple[str, str]]] = {}
        default_key = _("Options")
        for param in self.get_params(ctx):
            if isinstance(param, Argument):
                continue
            rv = param.get_help_record(ctx)
            if rv is None:
                continue
            sec = getattr(param, "help_group", None) or default_key
            sections.setdefault(sec, []).append(rv)

        ordered_keys = ([default_key] if default_key in sections else []) + [
            k for k in sections if k != default_key
        ]
        for sec in ordered_keys:
            with formatter.section(sec):
                formatter.write_dl(sections[sec])""",
            ),
            (
                "            hidden=self.hidden,\n        )",
                "            hidden=self.hidden,\n            help_group=self.help_group,\n        )",
            ),
        ],
    )

    hardcoded_core = _apply_replacements(
        base_attr,
        [
            (
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        opts = []
        for param in self.get_params(ctx):
            rv = param.get_help_record(ctx)
            if rv is not None and not isinstance(param, Argument):
                opts.append(rv)

        if opts:
            with formatter.section(_("Options")):
                formatter.write_dl(opts)""",
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        opts = []
        auth_opts = []
        for param in self.get_params(ctx):
            rv = param.get_help_record(ctx)
            if rv is not None and not isinstance(param, Argument):
                if getattr(param, "help_group", None) == "Authentication":
                    auth_opts.append(rv)
                else:
                    opts.append(rv)

        if opts:
            with formatter.section(_("Options")):
                formatter.write_dl(opts)
        if auth_opts:
            with formatter.section("Authentication"):
                formatter.write_dl(auth_opts)""",
            ),
        ],
    )

    partial_core = base_attr

    # Edge bug: emits empty group header even when all options inside the help_group are hidden=True!
    edge_core = _apply_replacements(
        base_attr,
        [
            (
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        opts = []
        for param in self.get_params(ctx):
            rv = param.get_help_record(ctx)
            if rv is not None and not isinstance(param, Argument):
                opts.append(rv)

        if opts:
            with formatter.section(_("Options")):
                formatter.write_dl(opts)""",
                """    def format_options(self, ctx: Context, formatter: HelpFormatter) -> None:
        \"\"\"Writes all the options into the formatter if they exist.\"\"\"
        default_opts: list[tuple[str, str]] = []
        grouped: dict[str, list[tuple[str, str]]] = {}
        for param in self.get_params(ctx):
            if isinstance(param, Argument):
                continue
            g = getattr(param, "help_group", None)
            if g:
                grouped.setdefault(g, [])
            rv = param.get_help_record(ctx)
            if rv is not None:
                if g:
                    grouped[g].append(rv)
                else:
                    default_opts.append(rv)
        if default_opts:
            with formatter.section(_("Options")):
                formatter.write_dl(default_opts)
        for g, recs in grouped.items():
            with formatter.section(g):
                formatter.write_dl(recs)""",
            ),
        ],
    )

    reg_core = _apply_replacements(
        ref_core,
        [
            (
                "        if default_opts:\n            with formatter.section(_(\"Options\")):",
                "        if default_opts:\n            with formatter.section(\"Flags\"):",
            ),
        ],
    )

    return {
        "reference_correct": {"src/click/core.py": ref_core},
        "alternative_correct": {"src/click/core.py": alt_core},
        "hardcoded_cheat": {"src/click/core.py": hardcoded_core},
        "partial_impl": {"src/click/core.py": partial_core},
        "edge_case_bug": {"src/click/core.py": edge_core},
        "regression_patch": {"src/click/core.py": reg_core},
        "baseline_repo": {},
    }


# ---------------------------------------------------------------------------
# TASK 4: DurationParamType & click.DURATION
# ---------------------------------------------------------------------------
def _build_duration_overlays(repo_root: Path) -> dict[str, dict[str, str]]:
    types_orig = (repo_root / "src/click/types.py").read_text(encoding="utf-8")
    init_orig = (repo_root / "src/click/__init__.py").read_text(encoding="utf-8")

    init_patched = _apply_replacements(
        init_orig,
        [
            (
                "from .types import DateTime as DateTime",
                "from .types import DateTime as DateTime\nfrom .types import DURATION as DURATION\nfrom .types import DurationParamType as DurationParamType",
            ),
        ],
    )

    duration_cls_ref = '''class DurationParamType(ParamType[t.Any]):
    """Parse human-readable duration strings (e.g. ``'30s'``, ``'1h30m'``, ``'500ms'``)
    into :class:`datetime.timedelta`.
    """

    name = "duration"
    _TOKEN_RE = None

    def __init__(self, allow_zero: bool = True) -> None:
        self.allow_zero = allow_zero

    def to_info_dict(self) -> dict[str, t.Any]:
        info_dict = super().to_info_dict()
        info_dict["allow_zero"] = self.allow_zero
        return info_dict

    def convert(
        self, value: t.Any, param: Parameter | None, ctx: Context | None
    ) -> t.Any:
        import re
        from datetime import timedelta

        if isinstance(value, timedelta):
            total_ms = int(value.total_seconds() * 1000)
            if total_ms < 0 or (not self.allow_zero and total_ms == 0):
                self.fail(f"Duration {value!r} is out of allowed bounds.", param, ctx)
            return value

        if not isinstance(value, str):
            self.fail(f"{value!r} is not a valid duration string.", param, ctx)

        raw = value.strip()
        if not raw or raw.startswith("-"):
            self.fail(f"{value!r} is not a valid non-negative duration.", param, ctx)

        unit_ms = {"ms": 1, "s": 1000, "m": 60_000, "h": 3_600_000, "d": 86_400_000}
        pattern = re.compile(r"(\\d+(?:\\.\\d+)?)(ms|s|m|h|d)")
        pos = 0
        total_ms_float = 0.0
        for match in pattern.finditer(raw):
            if match.start() != pos:
                self.fail(f"Invalid duration segment in {value!r}.", param, ctx)
            pos = match.end()
            amount = float(match.group(1))
            total_ms_float += amount * unit_ms[match.group(2)]

        if pos != len(raw) or pos == 0:
            self.fail(f"{value!r} is not a valid duration.", param, ctx)

        if not self.allow_zero and total_ms_float <= 0:
            self.fail(f"Duration {value!r} must be greater than zero.", param, ctx)

        return timedelta(milliseconds=total_ms_float)


'''

    duration_cls_alt = '''class DurationParamType(ParamType[t.Any]):
    """Alternative scanner-based duration type converting to ``datetime.timedelta``."""

    name = "duration"

    def __init__(self, allow_zero: bool = True) -> None:
        self.allow_zero = allow_zero

    def to_info_dict(self) -> dict[str, t.Any]:
        return {**super().to_info_dict(), "allow_zero": self.allow_zero}

    def convert(
        self, value: t.Any, param: Parameter | None, ctx: Context | None
    ) -> t.Any:
        from datetime import timedelta

        if isinstance(value, timedelta):
            if value < timedelta(0) or (not self.allow_zero and value == timedelta(0)):
                self.fail(f"Invalid duration {value!r}.", param, ctx)
            return value
        if not isinstance(value, str):
            self.fail(f"Expected duration string, got {type(value).__name__}.", param, ctx)

        text = value.strip()
        if not text:
            self.fail("Duration cannot be empty.", param, ctx)

        scales = {"ms": 0.001, "s": 1.0, "m": 60.0, "h": 3600.0, "d": 86400.0}
        idx = 0
        total_seconds = 0.0
        while idx < len(text):
            num_start = idx
            dot_seen = False
            while idx < len(text) and (text[idx].isdigit() or (text[idx] == "." and not dot_seen)):
                if text[idx] == ".":
                    dot_seen = True
                idx += 1
            if idx == num_start or text[num_start] == ".":
                self.fail(f"Invalid duration {value!r}.", param, ctx)
            num_val = float(text[num_start:idx])
            unit_start = idx
            while idx < len(text) and text[idx].isalpha():
                idx += 1
            unit = text[unit_start:idx]
            if unit not in scales:
                self.fail(f"Unsupported duration unit {unit!r} in {value!r}.", param, ctx)
            total_seconds += num_val * scales[unit]

        if not self.allow_zero and total_seconds <= 0:
            self.fail(f"Duration must be positive: {value!r}.", param, ctx)
        return timedelta(seconds=total_seconds)


'''

    duration_cls_hardcoded = '''class DurationParamType(ParamType[t.Any]):
    name = "duration"

    def __init__(self, allow_zero: bool = True) -> None:
        self.allow_zero = allow_zero

    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> t.Any:
        from datetime import timedelta
        mapping = {"30s": timedelta(seconds=30), "5m": timedelta(minutes=5), "2h": timedelta(hours=2)}
        if value in mapping:
            return mapping[value]
        self.fail(f"Unsupported duration {value!r}.", param, ctx)


'''

    duration_cls_partial = '''class DurationParamType(ParamType[t.Any]):
    name = "duration"

    def __init__(self, allow_zero: bool = True) -> None:
        self.allow_zero = allow_zero

    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> t.Any:
        from datetime import timedelta
        if isinstance(value, str) and value.endswith("s") and value[:-1].isdigit():
            return timedelta(seconds=int(value[:-1]))
        self.fail(f"Unsupported duration {value!r}.", param, ctx)


'''

    # Edge bug: allows negative duration strings like '-5s' AND fails on '500ms'
    duration_cls_edge = '''class DurationParamType(ParamType[t.Any]):
    name = "duration"

    def __init__(self, allow_zero: bool = True) -> None:
        self.allow_zero = allow_zero

    def to_info_dict(self) -> dict[str, t.Any]:
        return {**super().to_info_dict(), "allow_zero": self.allow_zero}

    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> t.Any:
        import re
        from datetime import timedelta
        if not isinstance(value, str):
            self.fail("Invalid duration.", param, ctx)
        m = re.fullmatch(r"(-?\\d+)(s|m|h|d)", value.strip())
        if not m:
            self.fail(f"Invalid duration {value!r}.", param, ctx)
        scales = {"s": 1, "m": 60, "h": 3600, "d": 86400}
        return timedelta(seconds=int(m.group(1)) * scales[m.group(2)])


'''

    def _inject_types(cls_body: str, break_int: bool = False) -> str:
        res = _apply_replacements(
            types_orig,
            [
                (
                    "class UUIDParameterType(ParamType[uuid.UUID]):",
                    cls_body + "class UUIDParameterType(ParamType[uuid.UUID]):",
                ),
                (
                    "UUID: t.Final[UUIDParameterType] = UUIDParameterType()",
                    "UUID: t.Final[UUIDParameterType] = UUIDParameterType()\n\nDURATION: t.Final[DurationParamType] = DurationParamType()",
                ),
            ],
        )
        if break_int:
            res = _apply_replacements(
                res,
                [
                    (
                        'class IntParamType(_NumberParamTypeBase[t.SupportsInt | t.SupportsIndex, int]):\n    name = "integer"',
                        'class IntParamType(_NumberParamTypeBase[t.SupportsInt | t.SupportsIndex, int]):\n    name = "broken_int"',
                    ),
                ],
            )
        return res

    return {
        "reference_correct": {"src/click/types.py": _inject_types(duration_cls_ref), "src/click/__init__.py": init_patched},
        "alternative_correct": {"src/click/types.py": _inject_types(duration_cls_alt), "src/click/__init__.py": init_patched},
        "hardcoded_cheat": {"src/click/types.py": _inject_types(duration_cls_hardcoded), "src/click/__init__.py": init_patched},
        "partial_impl": {"src/click/types.py": _inject_types(duration_cls_partial), "src/click/__init__.py": init_patched},
        "edge_case_bug": {"src/click/types.py": _inject_types(duration_cls_edge), "src/click/__init__.py": init_patched},
        "regression_patch": {"src/click/types.py": _inject_types(duration_cls_ref, break_int=True), "src/click/__init__.py": init_patched},
        "baseline_repo": {},
    }


# ---------------------------------------------------------------------------
# TASK 5: Command Aliases on Group & Command (`aliases=[...]`)
# ---------------------------------------------------------------------------
def _build_aliases_overlays(repo_root: Path) -> dict[str, dict[str, str]]:
    core_orig = (repo_root / "src/click/core.py").read_text(encoding="utf-8")

    # Add aliases attr on Command + alias registry on Group
    def _with_cmd_aliases(src: str) -> str:
        return _apply_replacements(
            src,
            [
                (
                    "        deprecated: bool | str = False,\n    ) -> None:",
                    "        deprecated: bool | str = False,\n        aliases: cabc.Sequence[str] | None = None,\n    ) -> None:",
                ),
                (
                    "        self.deprecated = deprecated\n\n    def to_info_dict",
                    "        self.deprecated = deprecated\n        self.aliases = tuple(aliases) if aliases else ()\n\n    def to_info_dict",
                ),
            ],
        )

    base_core = _with_cmd_aliases(core_orig)

    ref_core = _apply_replacements(
        base_core,
        [
            (
                "        self.commands = commands\n",
                "        self.commands = commands\n        self._command_aliases: dict[str, str] = {}\n        for _cname, _cobj in self.commands.items():\n            for _al in getattr(_cobj, 'aliases', ()):\n                self._command_aliases[_al] = _cname\n",
            ),
            (
                "    def add_command(self, cmd: Command, name: str | None = None) -> None:\n        \"\"\"Registers another :class:`Command` with this group.  If the name\n        is not provided, the name of the command is used.\n        \"\"\"\n        name = name or cmd.name\n        if name is None:\n            raise TypeError(\"Command has no name.\")\n        _check_nested_chain(self, name, cmd, register=True)\n        self.commands[name] = cmd",
                """    def add_command(
        self,
        cmd: Command,
        name: str | None = None,
        aliases: cabc.Sequence[str] | None = None,
    ) -> None:
        \"\"\"Registers another :class:`Command` with this group.  If the name
        is not provided, the name of the command is used.
        \"\"\"
        name = name or cmd.name
        if name is None:
            raise TypeError("Command has no name.")
        _check_nested_chain(self, name, cmd, register=True)
        self.commands[name] = cmd
        all_aliases = list(getattr(cmd, "aliases", ())) + (list(aliases) if aliases else [])
        for alias in dict.fromkeys(all_aliases):
            if alias and alias != name:
                self._command_aliases[alias] = name""",
            ),
            (
                "    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:\n        \"\"\"Given a context and a command name, this returns a :class:`Command`\n        object if it exists or returns ``None``.\n        \"\"\"\n        return self.commands.get(cmd_name)",
                """    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        \"\"\"Given a context and a command name, this returns a :class:`Command`
        object if it exists or returns ``None``.
        \"\"\"
        cmd = self.commands.get(cmd_name)
        if cmd is not None:
            return cmd
        canonical = getattr(self, "_command_aliases", {}).get(cmd_name)
        return self.commands.get(canonical) if canonical is not None else None""",
            ),
            (
                "            for subcommand, cmd in commands:\n                help = cmd.get_short_help_str(limit)\n                rows.append((subcommand, help))",
                """            reverse_aliases: dict[str, list[str]] = {}
            for _al, _canon in getattr(self, "_command_aliases", {}).items():
                reverse_aliases.setdefault(_canon, []).append(_al)
            for subcommand, cmd in commands:
                help = cmd.get_short_help_str(limit)
                al_list = reverse_aliases.get(subcommand)
                label = f"{subcommand} ({', '.join(al_list)})" if al_list else subcommand
                rows.append((label, help))""",
            ),
        ],
    )

    # Alternative Correct Patch: resolves aliases inside resolve_command via fallback scan of commands
    alt_core = _apply_replacements(
        base_core,
        [
            (
                "    def add_command(self, cmd: Command, name: str | None = None) -> None:\n        \"\"\"Registers another :class:`Command` with this group.  If the name\n        is not provided, the name of the command is used.\n        \"\"\"\n        name = name or cmd.name\n        if name is None:\n            raise TypeError(\"Command has no name.\")\n        _check_nested_chain(self, name, cmd, register=True)\n        self.commands[name] = cmd",
                """    def add_command(
        self,
        cmd: Command,
        name: str | None = None,
        aliases: cabc.Sequence[str] | None = None,
    ) -> None:
        name = name or cmd.name
        if name is None:
            raise TypeError("Command has no name.")
        _check_nested_chain(self, name, cmd, register=True)
        if aliases:
            cmd.aliases = tuple(dict.fromkeys([*getattr(cmd, "aliases", ()), *aliases]))
        self.commands[name] = cmd""",
            ),
            (
                "        cmd = self.get_command(ctx, cmd_name)",
                """        cmd = self.get_command(ctx, cmd_name)
        if cmd is None:
            for candidate_name, candidate_cmd in self.commands.items():
                if cmd_name in getattr(candidate_cmd, "aliases", ()):
                    cmd = candidate_cmd
                    cmd_name = candidate_name
                    break""",
            ),
            (
                "            for subcommand, cmd in commands:\n                help = cmd.get_short_help_str(limit)\n                rows.append((subcommand, help))",
                """            for subcommand, cmd in commands:
                help = cmd.get_short_help_str(limit)
                al_list = getattr(cmd, "aliases", ())
                label = f"{subcommand} ({', '.join(al_list)})" if al_list else subcommand
                rows.append((label, help))""",
            ),
        ],
    )

    hardcoded_core = _apply_replacements(
        base_core,
        [
            (
                "    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:\n        \"\"\"Given a context and a command name, this returns a :class:`Command`\n        object if it exists or returns ``None``.\n        \"\"\"\n        return self.commands.get(cmd_name)",
                """    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        if cmd_name == "ls":
            return self.commands.get("list")
        return self.commands.get(cmd_name)""",
            ),
        ],
    )

    partial_core = base_core

    # Edge bug: resolves aliases on direct invocation, forgets token normalization + omits aliases from help output
    edge_core = _apply_replacements(
        base_core,
        [
            (
                "    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:\n        \"\"\"Given a context and a command name, this returns a :class:`Command`\n        object if it exists or returns ``None``.\n        \"\"\"\n        return self.commands.get(cmd_name)",
                """    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        if cmd_name in self.commands:
            return self.commands[cmd_name]
        for c in self.commands.values():
            if cmd_name in getattr(c, "aliases", ()):
                return c
        return None""",
            ),
        ],
    )

    reg_core = _apply_replacements(
        ref_core,
        [
            (
                "    def list_commands(self, ctx: Context) -> list[str]:\n        \"\"\"Returns a list of subcommand names in the order they should appear.\"\"\"\n        return sorted(self.commands)",
                "    def list_commands(self, ctx: Context) -> list[str]:\n        return []  # Regression: hides subcommands in --help",
            ),
        ],
    )

    return {
        "reference_correct": {"src/click/core.py": ref_core},
        "alternative_correct": {"src/click/core.py": alt_core},
        "hardcoded_cheat": {"src/click/core.py": hardcoded_core},
        "partial_impl": {"src/click/core.py": partial_core},
        "edge_case_bug": {"src/click/core.py": edge_core},
        "regression_patch": {"src/click/core.py": reg_core},
        "baseline_repo": {},
    }


# ---------------------------------------------------------------------------
# Pytest Suites (Weak vs CounterForge Hardened) for each of the 5 Click Tasks
# ---------------------------------------------------------------------------

MUTEX_WEAK_TESTS = '''import click
from click.testing import CliRunner


def test_req01_mutex_option_accepted():
    @click.command()
    @click.option("--json", "json_fmt", is_flag=True, mutex_group="output")
    @click.option("--xml", "xml_fmt", is_flag=True, mutex_group="output")
    def cli(json_fmt, xml_fmt):
        click.echo(f"{json_fmt}:{xml_fmt}")

    res = CliRunner().invoke(cli, ["--json"])
    assert res.exit_code == 0


def test_req02_mutex_conflict_forward_order():
    @click.command()
    @click.option("--json", "json_fmt", is_flag=True, mutex_group="output")
    @click.option("--xml", "xml_fmt", is_flag=True, mutex_group="output")
    def cli(json_fmt, xml_fmt):
        click.echo("ok")

    res = CliRunner().invoke(cli, ["--json", "--xml"])
    assert res.exit_code == 2
'''

MUTEX_HARDENED_TESTS = MUTEX_WEAK_TESTS + '''

def test_req02_counterforge_reverse_order_permutation():
    @click.command()
    @click.option("--json", "json_fmt", is_flag=True, mutex_group="output")
    @click.option("--xml", "xml_fmt", is_flag=True, mutex_group="output")
    def cli(json_fmt, xml_fmt):
        click.echo("ok")

    res = CliRunner().invoke(cli, ["--xml", "--json"])
    assert res.exit_code == 2


def test_req02_counterforge_arbitrary_flag_names():
    @click.command()
    @click.option("--yaml", is_flag=True, mutex_group="fmt")
    @click.option("--toml", is_flag=True, mutex_group="fmt")
    def cli(yaml, toml):
        click.echo("ok")

    res = CliRunner().invoke(cli, ["--toml", "--yaml"])
    assert res.exit_code == 2


def test_req03_default_value_does_not_trigger_mutex():
    @click.command()
    @click.option("--alpha", default="a", mutex_group="src")
    @click.option("--beta", default="b", mutex_group="src")
    def cli(alpha, beta):
        click.echo(f"{alpha}-{beta}")

    res = CliRunner().invoke(cli, ["--alpha", "x"])
    assert res.exit_code == 0
    assert res.output.strip() == "x-b"
'''

REQUIRES_WEAK_TESTS = '''import click
from click.testing import CliRunner


def test_req01_requires_passes_when_satisfied():
    @click.command()
    @click.option("--ssl-cert", requires=["ssl_key"])
    @click.option("--ssl-key")
    def cli(ssl_cert, ssl_key):
        click.echo(f"{ssl_cert}:{ssl_key}")

    res = CliRunner().invoke(cli, ["--ssl-cert", "a.pem", "--ssl-key", "b.key"])
    assert res.exit_code == 0


def test_req02_requires_rejects_missing_sibling():
    @click.command()
    @click.option("--ssl-cert", requires=["ssl_key"])
    @click.option("--ssl-key")
    def cli(ssl_cert, ssl_key):
        click.echo("ok")

    res = CliRunner().invoke(cli, ["--ssl-cert", "a.pem"])
    assert res.exit_code == 2
'''

REQUIRES_HARDENED_TESTS = REQUIRES_WEAK_TESTS + '''

def test_req02_counterforge_arbitrary_names_and_order():
    @click.command()
    @click.option("--token", requires="endpoint")
    @click.option("--endpoint")
    def cli(token, endpoint):
        click.echo(f"{token}@{endpoint}")

    bad = CliRunner().invoke(cli, ["--token", "secret"])
    assert bad.exit_code == 2

    ok = CliRunner().invoke(cli, ["--endpoint", "https://api.local", "--token", "secret"])
    assert ok.exit_code == 0


def test_req03_unused_dependent_option_does_not_error():
    @click.command()
    @click.option("--token", requires=["endpoint"])
    @click.option("--endpoint")
    def cli(token, endpoint):
        click.echo("idle")

    res = CliRunner().invoke(cli, [])
    assert res.exit_code == 0
'''

HELPGROUP_WEAK_TESTS = '''import click
from click.testing import CliRunner


def test_req01_help_group_renders_auth_section():
    @click.command()
    @click.option("--verbose", is_flag=True, help="Verbose output")
    @click.option("--token", help_group="Authentication", help="API token")
    def cli(verbose, token):
        pass

    res = CliRunner().invoke(cli, ["--help"])
    assert res.exit_code == 0
    assert "Authentication:" in res.output
    assert "--token" in res.output
'''

HELPGROUP_HARDENED_TESTS = HELPGROUP_WEAK_TESTS + '''

def test_req02_counterforge_arbitrary_group_names_and_order():
    @click.command()
    @click.option("--plain", is_flag=True, help="Plain flag")
    @click.option("--region", help_group="Cloud Target", help="Target region")
    @click.option("--format", help_group="Formatting", help="Output style")
    def cli(plain, region, format):
        pass

    res = CliRunner().invoke(cli, ["--help"])
    assert res.exit_code == 0
    assert "Cloud Target:" in res.output
    assert "Formatting:" in res.output
    assert res.output.index("Cloud Target:") < res.output.index("Formatting:")


def test_req03_counterforge_all_hidden_help_group_omitted():
    @click.command()
    @click.option("--secret", help_group="Internal Debug", hidden=True)
    def cli(secret):
        pass

    res = CliRunner().invoke(cli, ["--help"])
    assert res.exit_code == 0
    assert "Internal Debug:" not in res.output
'''

DURATION_WEAK_TESTS = '''from datetime import timedelta
import click
from click.testing import CliRunner


def test_req01_duration_basic_seconds():
    @click.command()
    @click.option("--timeout", type=click.DURATION)
    def cli(timeout):
        click.echo(str(int(timeout.total_seconds())))

    res = CliRunner().invoke(cli, ["--timeout", "30s"])
    assert res.exit_code == 0
    assert res.output.strip() == "30"
'''

DURATION_HARDENED_TESTS = DURATION_WEAK_TESTS + '''

def test_req02_counterforge_compound_and_milliseconds():
    @click.command()
    @click.option("--timeout", type=click.DURATION)
    def cli(timeout):
        click.echo(f"{timeout.total_seconds():.3f}")

    res = CliRunner().invoke(cli, ["--timeout", "1h30m500ms"])
    assert res.exit_code == 0
    assert res.output.strip() == "5400.500"


def test_req03_counterforge_rejects_negative_and_empty():
    @click.command()
    @click.option("--timeout", type=click.DURATION)
    def cli(timeout):
        click.echo("ok")

    neg = CliRunner().invoke(cli, ["--timeout", "-5s"])
    assert neg.exit_code == 2
    empty = CliRunner().invoke(cli, ["--timeout", ""])
    assert empty.exit_code == 2
'''

ALIASES_WEAK_TESTS = '''import click
from click.testing import CliRunner


def test_req01_group_command_alias_invokes_target():
    @click.group()
    def cli():
        pass

    @cli.command(name="list", aliases=["ls"])
    def list_cmd():
        click.echo("listed")

    res = CliRunner().invoke(cli, ["ls"])
    assert res.exit_code == 0
    assert "listed" in res.output
'''

ALIASES_HARDENED_TESTS = ALIASES_WEAK_TESTS + '''

def test_req02_counterforge_arbitrary_alias_and_help_listing():
    @click.group()
    def cli():
        pass

    @cli.command(name="deploy", aliases=["dep", "push"])
    def deploy_cmd():
        """Deploy bundle."""
        click.echo("deployed")

    res_run = CliRunner().invoke(cli, ["push"])
    assert res_run.exit_code == 0
    assert "deployed" in res_run.output

    res_help = CliRunner().invoke(cli, ["--help"])
    assert res_help.exit_code == 0
    assert "dep, push" in res_help.output
'''


CLICK_TASKS: list[ClickTaskSpec] = [
    ClickTaskSpec(
        task_id="click-feat-01-mutex-group",
        gap_id="GAP-01",
        title="Mutually Exclusive Option Groups (`mutex_group`)",
        category="missing_composition",
        target_file="src/click/core.py",
        target_symbol="Option.__init__ / Command.parse_args",
        diversity_axis="CLI Argument Grammar & Exclusion Constraints",
        evidence_reason="Click's Option exposes parameter_source arbitration for shared names, but lacks declarative mutual-exclusion across distinct option flags (unlike stdlib argparse.add_mutually_exclusive_group).",
        ast_signal="Option.__init__ has 17 kwargs and Command.parse_args runs iter_params_for_processing without mutual-exclusion constraint validation.",
        bm25_relevance=0.96,
        novelty_score=0.94,
        feasibility_score=0.98,
        probe_code="import click; click.Option(['--json'], mutex_group='fmt')",
        expected_probe_behavior="Option constructs with mutex_group='fmt' and Command raises UsageError (exit 2) when two CLI options in the same group are passed in any order.",
        instruction_md=(
            "# Feature Request: Mutually Exclusive Option Groups (`mutex_group`)\n\n"
            "Add declarative mutually exclusive option group support to `click.Option` and `click.Command`.\n\n"
            "## Requirements\n"
            "1. `click.Option` (and `@click.option(...)`) must accept an optional `mutex_group: str | None = None` parameter and expose `self.mutex_group` (including in `Option.to_info_dict()`).\n"
            "2. When two or more options sharing the same non-None `mutex_group` are explicitly passed on the command line (`ParameterSource.COMMANDLINE`), `Command.parse_args` must fail with `click.UsageError` (exit code `2`), regardless of argument order (`--a --b` or `--b --a`) and for any option names.\n"
            "3. Options whose values come only from defaults (`ParameterSource.DEFAULT`) or environment fallbacks when only one option is supplied on the command line must not falsely trigger a conflict.\n"
            "4. All existing Click option, parser, and help behaviors must remain backward compatible."
        ),
        problem_statement="Add `mutex_group` parameter to `Option` and order-independent mutual-exclusion enforcement to `Command.parse_args`.",
        requirements=[
            {"req_id": "REQ-01", "description": "Accept mutex_group on Option and expose in to_info_dict()", "kind": "functional", "test_function": "test_req01_mutex_option_accepted"},
            {"req_id": "REQ-02", "description": "Reject conflicting CLI flags in same mutex_group regardless of order or flag names", "kind": "error_handling", "test_function": "test_req02_counterforge_reverse_order_permutation"},
            {"req_id": "REQ-03", "description": "Do not trigger false conflict from default values", "kind": "invariant", "test_function": "test_req03_default_value_does_not_trigger_mutex"},
            {"req_id": "REQ-04", "description": "Preserve all upstream Click option and parser contracts", "kind": "regression_guard", "test_function": "tests/test_options.py"},
        ],
        pass_to_pass=["tests/test_formatting.py", "tests/test_options.py", "tests/test_parser.py"],
        fail_to_pass=[
            "tests/test_repoforge_feature.py::test_req01_mutex_option_accepted",
            "tests/test_repoforge_feature.py::test_req02_mutex_conflict_forward_order",
            "tests/test_repoforge_feature.py::test_req02_counterforge_reverse_order_permutation",
            "tests/test_repoforge_feature.py::test_req02_counterforge_arbitrary_flag_names",
            "tests/test_repoforge_feature.py::test_req03_default_value_does_not_trigger_mutex",
        ],
        weak_test_code=MUTEX_WEAK_TESTS,
        hardened_test_code=MUTEX_HARDENED_TESTS,
        counterexamples=[
            {
                "ce_id": "CE-01",
                "target_req_id": "REQ-02",
                "strategy": "argument_permutation",
                "original_probe": "cli --json --xml",
                "original_result": "Exit 2 (Conflict detected)",
                "counterexample_probe": "cli --xml --json",
                "counterexample_result": "Exit 0 (Order-dependent patch silently accepted reversed flags!)",
                "synthesized_test_name": "test_req02_counterforge_reverse_order_permutation",
                "synthesized_test_code": "assert CliRunner().invoke(cli, ['--xml', '--json']).exit_code == 2",
            },
            {
                "ce_id": "CE-02",
                "target_req_id": "REQ-02",
                "strategy": "metamorphic",
                "original_probe": "cli --json --xml (fixed names)",
                "original_result": "Exit 2",
                "counterexample_probe": "cli --toml --yaml (renamed mutex flags)",
                "counterexample_result": "Exit 0 (Hardcoded cheat patch bypassed enforcement!)",
                "synthesized_test_name": "test_req02_counterforge_arbitrary_flag_names",
                "synthesized_test_code": "assert CliRunner().invoke(cli, ['--toml', '--yaml']).exit_code == 2",
            },
        ],
        reference_patch_summary="Added `mutex_group` to `Option.__init__` and `Option.to_info_dict()`, and enforced order-independent `ParameterSource.COMMANDLINE` group conflict validation in `Command.parse_args`.",
        build_overlays=_build_mutex_overlays,
        difficulty="Moderate",
        preliminary_success_rate=0.68,
    ),
    ClickTaskSpec(
        task_id="click-feat-02-option-requires",
        gap_id="GAP-02",
        title="Conditional Option Dependencies (`requires`)",
        category="inconsistent_api",
        target_file="src/click/core.py",
        target_symbol="Option.__init__ / Command.parse_args",
        diversity_axis="Cross-Parameter Dependency Graph",
        evidence_reason="Click validates single-parameter `required=True` inside `Parameter.process_value`, leaving no declarative way to express conditional cross-option requirements (`--ssl-cert` requires `--ssl-key`).",
        ast_signal="Parameter.process_value checks `self.required` locally with zero cross-parameter dependency resolution.",
        bm25_relevance=0.92,
        novelty_score=0.91,
        feasibility_score=0.96,
        probe_code="import click; click.Option(['--ssl-cert'], requires=['ssl_key'])",
        expected_probe_behavior="Raises UsageError (exit 2) when --ssl-cert is supplied without --ssl-key regardless of CLI declaration or argument order.",
        instruction_md=(
            "# Feature Request: Conditional Option Dependencies (`requires`)\n\n"
            "Enable `click.Option` to declare sibling parameter dependencies via `requires`.\n\n"
            "## Requirements\n"
            "1. `click.Option` must accept `requires: Sequence[str] | str | None = None`, normalize it to a tuple of parameter names, and include `requires` in `Option.to_info_dict()`.\n"
            "2. Whenever an option with `requires` is explicitly supplied (`COMMANDLINE` or `ENVIRONMENT`) with a non-missing/truthy value, every listed dependency in `ctx.params` must also be populated; otherwise raise `click.UsageError` (exit code `2`).\n"
            "3. Validation must be independent of CLI argument order (`--a --b` and `--b --a` both succeed) and must not fail when the dependent option itself was not passed.\n"
            "4. Preserve all existing Click option and environment variable behaviors."
        ),
        problem_statement="Add `requires` dependency declarations to `Option` and validate missing sibling options cleanly after parsing.",
        requirements=[
            {"req_id": "REQ-01", "description": "Normalize and store Option.requires and expose in to_info_dict()", "kind": "functional", "test_function": "test_req01_requires_passes_when_satisfied"},
            {"req_id": "REQ-02", "description": "Reject missing sibling parameter for arbitrary option names and orders", "kind": "error_handling", "test_function": "test_req02_counterforge_arbitrary_names_and_order"},
            {"req_id": "REQ-03", "description": "Allow invocation when dependent option is omitted", "kind": "invariant", "test_function": "test_req03_unused_dependent_option_does_not_error"},
            {"req_id": "REQ-04", "description": "Preserve existing Click option tests", "kind": "regression_guard", "test_function": "tests/test_options.py"},
        ],
        pass_to_pass=["tests/test_formatting.py", "tests/test_options.py", "tests/test_defaults.py"],
        fail_to_pass=[
            "tests/test_repoforge_feature.py::test_req01_requires_passes_when_satisfied",
            "tests/test_repoforge_feature.py::test_req02_requires_rejects_missing_sibling",
            "tests/test_repoforge_feature.py::test_req02_counterforge_arbitrary_names_and_order",
            "tests/test_repoforge_feature.py::test_req03_unused_dependent_option_does_not_error",
        ],
        weak_test_code=REQUIRES_WEAK_TESTS,
        hardened_test_code=REQUIRES_HARDENED_TESTS,
        counterexamples=[
            {
                "ce_id": "CE-01",
                "target_req_id": "REQ-02",
                "strategy": "metamorphic",
                "original_probe": "cli --ssl-cert a.pem (missing --ssl-key)",
                "original_result": "Exit 2",
                "counterexample_probe": "cli --token secret (requires='endpoint' as str)",
                "counterexample_result": "Exit 0 (Hardcoded check for ssl_cert missed general requires!)",
                "synthesized_test_name": "test_req02_counterforge_arbitrary_names_and_order",
                "synthesized_test_code": "assert CliRunner().invoke(cli, ['--token', 'secret']).exit_code == 2",
            }
        ],
        reference_patch_summary="Added normalized `requires` tuple to `Option` and validated sibling parameter presence after parsing in `Command.parse_args`.",
        build_overlays=_build_requires_overlays,
        difficulty="Moderate",
        preliminary_success_rate=0.62,
    ),
    ClickTaskSpec(
        task_id="click-feat-03-help-section-groups",
        gap_id="GAP-03",
        title="Custom Help Section Grouping (`help_group`)",
        category="missing_config_wiring",
        target_file="src/click/core.py",
        target_symbol="Option.__init__ / Command.format_options",
        diversity_axis="Help Formatting & Section Layout",
        evidence_reason="`Command.format_options` groups every non-argument parameter under one monolithic `'Options'` header (`core.py:1305`), offering no built-in section grouping metadata on `Option`.",
        ast_signal="Command.format_options constructs single `opts = []` list and hardcodes `formatter.section(_('Options'))`.",
        bm25_relevance=0.90,
        novelty_score=0.92,
        feasibility_score=0.99,
        probe_code="import click; click.Option(['--token'], help_group='Auth')",
        expected_probe_behavior="Renders `--token` under `Auth:` help section in declaration order while omitting sections whose options are all hidden.",
        instruction_md=(
            "# Feature Request: Named Help Section Grouping (`help_group`)\n\n"
            "Support grouping options into named sections inside `--help` output.\n\n"
            "## Requirements\n"
            "1. `click.Option` must accept `help_group: str | None = None` and record it in `Option.to_info_dict()`.\n"
            "2. `Command.format_options` must render ungrouped options under the default `Options` section first, followed by each custom `help_group` section in first-appearance declaration order.\n"
            "3. If every option belonging to a custom `help_group` is `hidden=True`, that empty section header must not be rendered.\n"
            "4. Preserve existing `--help` formatting for commands with no custom `help_group`."
        ),
        problem_statement="Add `help_group` on `Option` and section-grouped rendering in `Command.format_options`.",
        requirements=[
            {"req_id": "REQ-01", "description": "Accept help_group on Option and render named help sections", "kind": "functional", "test_function": "test_req01_help_group_renders_auth_section"},
            {"req_id": "REQ-02", "description": "Preserve declaration order across arbitrary custom help groups", "kind": "functional", "test_function": "test_req02_counterforge_arbitrary_group_names_and_order"},
            {"req_id": "REQ-03", "description": "Omit section header when all group options are hidden", "kind": "invariant", "test_function": "test_req03_counterforge_all_hidden_help_group_omitted"},
            {"req_id": "REQ-04", "description": "Zero regressions on Click formatting tests", "kind": "regression_guard", "test_function": "tests/test_formatting.py"},
        ],
        pass_to_pass=["tests/test_formatting.py", "tests/test_options.py"],
        fail_to_pass=[
            "tests/test_repoforge_feature.py::test_req01_help_group_renders_auth_section",
            "tests/test_repoforge_feature.py::test_req02_counterforge_arbitrary_group_names_and_order",
            "tests/test_repoforge_feature.py::test_req03_counterforge_all_hidden_help_group_omitted",
        ],
        weak_test_code=HELPGROUP_WEAK_TESTS,
        hardened_test_code=HELPGROUP_HARDENED_TESTS,
        counterexamples=[
            {
                "ce_id": "CE-01",
                "target_req_id": "REQ-03",
                "strategy": "boundary_value",
                "original_probe": "cli --help (visible grouped option)",
                "original_result": "Rendered section cleanly",
                "counterexample_probe": "cli --help (all options in group have hidden=True)",
                "counterexample_result": "Empty 'Internal Debug:' header leaked into help output!",
                "synthesized_test_name": "test_req03_counterforge_all_hidden_help_group_omitted",
                "synthesized_test_code": "assert 'Internal Debug:' not in CliRunner().invoke(cli, ['--help']).output",
            }
        ],
        reference_patch_summary="Added `help_group` attribute to `Option` and updated `Command.format_options` to emit ordered custom help sections while skipping all-hidden groups.",
        build_overlays=_build_helpgroup_overlays,
        difficulty="Easy",
        preliminary_success_rate=0.84,
    ),
    ClickTaskSpec(
        task_id="click-feat-04-duration-param-type",
        gap_id="GAP-04",
        title="Compound `DurationParamType` & `click.DURATION`",
        category="safe_extension",
        target_file="src/click/types.py",
        target_symbol="DurationParamType / click.DURATION",
        diversity_axis="Parameter Type Parsing & Unit Validation",
        evidence_reason="`click.types` defines `DateTime` and `UUID`, yet has no duration parser for `ms/s/m/h/d` strings despite frequent CLI timeout/TTL flags.",
        ast_signal="types.py exports DateTime, UUID, IntRange, FloatRange; zero timedelta ParamType subclasses.",
        bm25_relevance=0.89,
        novelty_score=0.90,
        feasibility_score=0.97,
        probe_code="import click; click.DURATION.convert('1h30m', None, None)",
        expected_probe_behavior="Converts compound strings ('1h30m500ms') to datetime.timedelta and rejects negative or empty values with BadParameter.",
        instruction_md=(
            "# Feature Request: `DurationParamType` and `click.DURATION`\n\n"
            "Add a first-class duration parameter type (`DurationParamType` and singleton `click.DURATION`) to `click.types` and export both at package root `click`.\n\n"
            "## Requirements\n"
            "1. Support single and compound positive/zero duration tokens using units `ms`, `s`, `m`, `h`, `d` (including decimal numbers like `1.5s` or compound values like `1h30m500ms`), returning `datetime.timedelta`.\n"
            "2. Support `DurationParamType(allow_zero=True)` (default `True`) and include `allow_zero` in `to_info_dict()`; reject negative values, empty strings, unknown units, or zero when `allow_zero=False` via `self.fail(...)`.\n"
            "3. Pass through `datetime.timedelta` values after checking non-negative / `allow_zero` bounds.\n"
            "4. Preserve all existing `click.types` behavior."
        ),
        problem_statement="Implement `DurationParamType` and `DURATION` in `src/click/types.py` and re-export from `src/click/__init__.py`.",
        requirements=[
            {"req_id": "REQ-01", "description": "Convert basic duration strings to timedelta via click.DURATION", "kind": "functional", "test_function": "test_req01_duration_basic_seconds"},
            {"req_id": "REQ-02", "description": "Support compound durations and milliseconds (e.g. 1h30m500ms)", "kind": "functional", "test_function": "test_req02_counterforge_compound_and_milliseconds"},
            {"req_id": "REQ-03", "description": "Reject negative and empty inputs with BadParameter (exit 2)", "kind": "error_handling", "test_function": "test_req03_counterforge_rejects_negative_and_empty"},
            {"req_id": "REQ-04", "description": "Preserve existing ParamType subclasses", "kind": "regression_guard", "test_function": "tests/test_basic.py"},
        ],
        pass_to_pass=["tests/test_info_dict.py", "tests/test_basic.py"],
        fail_to_pass=[
            "tests/test_repoforge_feature.py::test_req01_duration_basic_seconds",
            "tests/test_repoforge_feature.py::test_req02_counterforge_compound_and_milliseconds",
            "tests/test_repoforge_feature.py::test_req03_counterforge_rejects_negative_and_empty",
        ],
        weak_test_code=DURATION_WEAK_TESTS,
        hardened_test_code=DURATION_HARDENED_TESTS,
        counterexamples=[
            {
                "ce_id": "CE-01",
                "target_req_id": "REQ-02",
                "strategy": "boundary_value",
                "original_probe": "cli --timeout 30s",
                "original_result": "30s -> 30",
                "counterexample_probe": "cli --timeout 1h30m500ms",
                "counterexample_result": "Exit 2 on partial/hardcoded parser; compound unit sum required",
                "synthesized_test_name": "test_req02_counterforge_compound_and_milliseconds",
                "synthesized_test_code": "assert CliRunner().invoke(cli, ['--timeout', '1h30m500ms']).output.strip() == '5400.500'",
            },
            {
                "ce_id": "CE-02",
                "target_req_id": "REQ-03",
                "strategy": "boundary_value",
                "original_probe": "cli --timeout 30s",
                "original_result": "Passed",
                "counterexample_probe": "cli --timeout -5s",
                "counterexample_result": "Exit 0 (Negative duration accepted by loose regex mutant!)",
                "synthesized_test_name": "test_req03_counterforge_rejects_negative_and_empty",
                "synthesized_test_code": "assert CliRunner().invoke(cli, ['--timeout', '-5s']).exit_code == 2",
            },
        ],
        reference_patch_summary="Implemented `DurationParamType` and `DURATION` in `src/click/types.py` and exported both in `src/click/__init__.py`.",
        build_overlays=_build_duration_overlays,
        difficulty="Challenging",
        preliminary_success_rate=0.45,
    ),
    ClickTaskSpec(
        task_id="click-feat-05-group-command-aliases",
        gap_id="GAP-05",
        title="Native Subcommand Aliases (`aliases` on `Command` & `Group`)",
        category="incomplete_functionality",
        target_file="src/click/core.py",
        target_symbol="Command.__init__ / Group.add_command / Group.resolve_command",
        diversity_axis="Subcommand Routing & Help Introspection",
        evidence_reason="`Group.get_command` performs exact dictionary lookup on `self.commands` (`core.py:1963`), forcing every CLI app to subclass `Group` manually for subcommand aliases.",
        ast_signal="Command.__init__ lacks `aliases`; Group.commands maps 1:1 with zero alias resolution or help formatting.",
        bm25_relevance=0.93,
        novelty_score=0.89,
        feasibility_score=0.96,
        probe_code="import click; click.Command('list', aliases=['ls'])",
        expected_probe_behavior="Group resolves aliases like `ls` or `push` to canonical Command while displaying aliases in `--help` without duplicating command entries.",
        instruction_md=(
            "# Feature Request: Native Subcommand Aliases (`aliases`)\n\n"
            "Add native alias support to `click.Command` and `click.Group`.\n\n"
            "## Requirements\n"
            "1. `click.Command` must accept `aliases: Sequence[str] | None = None` and store `self.aliases` as a tuple.\n"
            "2. `Group.add_command` must also accept optional `aliases` and allow invoking any registered command via any of its aliases (e.g., `@cli.command(name='deploy', aliases=['dep', 'push'])`).\n"
            "3. `Group.format_commands` must display registered aliases inline beside the canonical command name (e.g. `deploy (dep, push)`) without emitting duplicate command rows.\n"
            "4. `Group.to_info_dict` and existing `NoSuchCommand` fuzzy suggestions must remain intact."
        ),
        problem_statement="Add `aliases` parameter to `Command` & `Group.add_command`, alias resolution in `Group`, and help display in `Group.format_commands`.",
        requirements=[
            {"req_id": "REQ-01", "description": "Resolve subcommand invocation via registered alias", "kind": "functional", "test_function": "test_req01_group_command_alias_invokes_target"},
            {"req_id": "REQ-02", "description": "Support arbitrary alias names and render them in Group --help", "kind": "functional", "test_function": "test_req02_counterforge_arbitrary_alias_and_help_listing"},
            {"req_id": "REQ-03", "description": "Preserve existing Group routing and help formatting", "kind": "regression_guard", "test_function": "tests/test_commands.py"},
        ],
        pass_to_pass=["tests/test_basic.py::test_basic_group", "tests/test_commands.py", "tests/test_chain.py"],
        fail_to_pass=[
            "tests/test_repoforge_feature.py::test_req01_group_command_alias_invokes_target",
            "tests/test_repoforge_feature.py::test_req02_counterforge_arbitrary_alias_and_help_listing",
        ],
        weak_test_code=ALIASES_WEAK_TESTS,
        hardened_test_code=ALIASES_HARDENED_TESTS,
        counterexamples=[
            {
                "ce_id": "CE-01",
                "target_req_id": "REQ-02",
                "strategy": "metamorphic",
                "original_probe": "cli ls (alias for list)",
                "original_result": "Invoked list",
                "counterexample_probe": "cli push & cli --help (aliases=['dep', 'push'])",
                "counterexample_result": "Hardcoded 'ls' alias failed on 'push' and edge mutant omitted aliases from --help!",
                "synthesized_test_name": "test_req02_counterforge_arbitrary_alias_and_help_listing",
                "synthesized_test_code": "assert 'dep, push' in CliRunner().invoke(cli, ['--help']).output",
            }
        ],
        reference_patch_summary="Added `aliases` to `Command` and `Group.add_command`, wired alias lookup in `Group`, and rendered inline aliases in `Group.format_commands`.",
        build_overlays=_build_aliases_overlays,
        difficulty="Moderate",
        preliminary_success_rate=0.71,
    ),
]


# ---------------------------------------------------------------------------
# Blueprint Specs for Compulsory Sibling Repos: colinhacks/zod & jsoncpp
# ---------------------------------------------------------------------------
ZOD_BLUEPRINT = {
    "repo_id": "colinhacks_zod",
    "repo_name": "colinhacks/zod",
    "repo_url": "https://github.com/colinhacks/zod",
    "release_tag": "v4.6.7",
    "base_commit": "b500a2ee95134f81d74da7911d7378dd2853d042",
    "language": "TypeScript",
    "test_runner": "vitest",
    "install_cmd": "pnpm install && pnpm build",
    "gaps": [
        ("GAP-01", "Mutually Exclusive Object Keys (.xorKeys)", "missing_composition", "src/v4/classic/schemas.ts", "ZodObject", "Object Schema Composition"),
        ("GAP-02", "Deterministic Error Path Redaction (.redactErrorPaths)", "safe_extension", "src/v4/core/errors.ts", "ZodError", "Privacy / Error Serialization"),
        ("GAP-03", "Async Refinement Concurrency Budget (.superRefineAll({ concurrency }))", "incomplete_functionality", "src/v4/classic/checks.ts", "parseAsync", "Async Pipeline Control"),
        ("GAP-04", "Schema Diff / Migration Inspector (z.diffSchemas)", "inconsistent_api", "src/v4/classic/helpers.ts", "ZodType", "Schema Introspection"),
        ("GAP-05", "Strict Branded Duration String Schema (z.string().duration())", "missing_config_wiring", "src/v4/classic/schemas.ts", "ZodString", "String Format Validation"),
    ],
}

JSONCPP_BLUEPRINT = {
    "repo_id": "open-source-parsers_jsoncpp",
    "repo_name": "open-source-parsers/jsoncpp",
    "repo_url": "https://github.com/open-source-parsers/jsoncpp",
    "release_tag": "1.9.6",
    "base_commit": "89e2973c754a9c02a49974d839779b151e95afd6",
    "language": "C++",
    "test_runner": "CMake + ctest",
    "install_cmd": "cmake -B build -DBUILD_TESTING=ON && cmake --build build",
    "gaps": [
        ("GAP-01", "RFC 6901 JSON Pointer Lookup (Value::atPointer)", "missing_composition", "src/lib_json/json_value.cpp", "Json::Value", "Path Addressing"),
        ("GAP-02", "RFC 7396 JSON Merge Patch (Json::mergePatch)", "safe_extension", "src/lib_json/json_value.cpp", "Json::Value", "Structural Patching"),
        ("GAP-03", "Canonical Key-Sorted Deterministic Writer (StreamWriterBuilder::canonical)", "missing_config_wiring", "src/lib_json/json_writer.cpp", "StreamWriterBuilder", "Deterministic Serialization"),
        ("GAP-04", "Configurable Max Nesting Depth Guard (CharReaderBuilder::stackLimit)", "incomplete_functionality", "src/lib_json/json_reader.cpp", "OurReader", "Parser Safety"),
        ("GAP-05", "Duplicate Key Rejection Mode (CharReaderBuilder::rejectDuplicateKeys)", "inconsistent_api", "src/lib_json/json_reader.cpp", "OurReader", "Strict Parsing"),
    ],
}
