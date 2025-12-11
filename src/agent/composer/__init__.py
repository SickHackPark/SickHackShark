"""
Composer Package

This package provides functionality to compose agents from configuration files.
"""

from .deep_agent_composer import (
    create_subagents,
    compose_agent_from_yaml
)

from .single_agent_composer import (
    compose_single_agent_from_yaml
)

from .common_func import (
    load_config,
    make_backend,
    create_middleware_list
)

__all__ = [
    "load_config",
    "make_backend",
    "create_middleware_list",
    "create_subagents",
    "compose_agent_from_yaml",
    "compose_single_agent_from_yaml"
]