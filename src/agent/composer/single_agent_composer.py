"""
Single Agent Composer Module

This module provides functionality to compose a single agent using YAML configuration.
"""

import yaml
from typing import Dict, Any, List, Optional
import os
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain.agents.middleware import (
    ContextEditingMiddleware, 
    ClearToolUsesEdit, 
    ModelFallbackMiddleware
)

from agent.common.config import get_models
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend

from agent.middleware.important_notes import ImportantNotesMiddleware
from agent.middleware.long_chain_wake_up import LongChainWakeUp
from agent.models.agent_response import FlagResponse
from agent.tools.http_request import curl
from agent.tools.kali import get_kali_openapi_spec
from agent.tools.python_code import execute_python_code_command

main_model, backup_model = get_models()

# Import common functions
from .common_func import load_config, make_backend, create_middleware_list


def compose_single_agent_from_yaml(config_path: str | None = None) -> Any:
    """
    Compose a single agent from YAML configuration.
    
    Args:
        config_path (str): Path to the YAML configuration file
        
    Returns:
        Configured agent
    """
    config = load_config(config_path, "single_agent_config.yaml")
    
    # Create tools map
    tools_map = {
        "curl": curl,
        "execute_python_code_command": execute_python_code_command,
        "get_kali_openapi_spec": get_kali_openapi_spec
    }
    
    # Resolve main agent tools
    main_agent_tools = []
    for tool_name in config.get("tools", []):
        if tool_name in tools_map:
            main_agent_tools.append(tools_map[tool_name])
    
    # Create middleware
    middleware = create_middleware_list(config.get("middleware", []))
    
    # Create backend
    def backend_factory(runtime):
        return make_backend(runtime, config.get("filesystem_backend", {}))
    
    # Create the agent
    agent = create_deep_agent(
        model=main_model,
        system_prompt=config["system_prompt"],
        response_format=FlagResponse,
        tools=main_agent_tools,
        middleware=middleware,
        backend=backend_factory
    )
    
    return agent


# Example usage
if __name__ == "__main__":
    # Create a simple CTF agent from YAML config
    ctf_agent = compose_single_agent_from_yaml()
    
    print("Single CTF agent created successfully from YAML config!")