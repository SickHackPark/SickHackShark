"""
Common Functions Module

This module provides common functions shared by different agent composers.
"""

import yaml
from typing import Dict, Any, List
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


def load_config(config_path: str, default_config_name: str = "config.yaml") -> Dict[Any, Any]:
    """
    Load configuration from a YAML file.
    
    Args:
        config_path (str): Path to the YAML configuration file
        default_config_name (str): Default config file name if config_path is None
        
    Returns:
        dict: Configuration dictionary
    """
    # If no config path provided, use the default config file in the same directory
    if config_path is None:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(current_dir, default_config_name)
    # If config_path is a relative path, resolve it relative to the current file's directory
    elif not os.path.isabs(config_path):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(current_dir, config_path)
    
    with open(config_path, 'r', encoding='utf-8') as file:
        return yaml.safe_load(file)


def make_backend(runtime, filesystem_config: Dict[str, Any]) -> CompositeBackend:
    """
    Create a composite backend based on configuration.
    
    Args:
        runtime: The runtime environment
        filesystem_config (dict): Filesystem backend configuration
        
    Returns:
        CompositeBackend: Configured composite backend
    """
    return CompositeBackend(
        default=StateBackend(runtime),
        routes={
            "/memories/": StoreBackend(runtime),
            filesystem_config["route"]: FilesystemBackend(
                root_dir=filesystem_config["root_dir"],
                virtual_mode=filesystem_config.get("virtual_mode", False)
            )
        }
    )


def create_middleware_list(middleware_configs: List[Dict[str, Any]]) -> List[Any]:
    """
    Create middleware list based on configuration.
    
    Args:
        middleware_configs (list): List of middleware configurations
        
    Returns:
        list: Configured middleware list
    """
    middlewares = []
    
    for config in middleware_configs:
        middleware_type = config.get("type")
        
        if middleware_type == "ModelFallbackMiddleware":
            middlewares.append(ModelFallbackMiddleware(
                main_model,
                backup_model
            ))
        elif middleware_type == "ImportantNotesMiddleware":
            middlewares.append(ImportantNotesMiddleware())
        elif middleware_type == "ContextEditingMiddleware":
            edits = []
            for edit_config in config.get("edits", []):
                edit_type = edit_config.get("type")
                if edit_type == "LongChainWakeUp":
                    edits.append(LongChainWakeUp(
                        max_consecutive_counts=edit_config.get("max_consecutive_counts", 20),
                        important_tool_name=edit_config.get("important_tool_name", "write_important_notes"),
                        exclude_tools=edit_config.get("exclude_tools", ["write_todos"])
                    ))
                elif edit_type == "ClearToolUsesEdit":
                    edits.append(ClearToolUsesEdit(
                        trigger=edit_config.get("trigger", 100000),
                        keep=edit_config.get("keep", 3),
                        exclude_tools=edit_config.get("exclude_tools", []),
                        clear_tool_inputs=edit_config.get("clear_tool_inputs", False)
                    ))
            middlewares.append(ContextEditingMiddleware(edits=edits))
            
    return middlewares