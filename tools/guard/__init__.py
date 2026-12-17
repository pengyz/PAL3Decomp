"""管线并发守卫（pipeline concurrency guard）。

零依赖、只读：只读 /proc 与命令行，不写 data/，不改 pipeline/cli.py。
"""
from .preflight import (  # noqa: F401
    CENSUS_SCRIPT,
    OCCUPYING_SUBCOMMANDS,
    Occupant,
    PopenSource,
    ProbeResult,
    ProcessInfo,
    ancestors_of,
    classify,
    find_occupants,
    main,
    preflight,
    read_processes,
    render_report,
)
