"""
TokenForge Core - Configuration Manager
配置管理模块
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


DEFAULT_CONFIG = {
    "version": "1.0.0",
    "general": {
        "default_model": "gpt-4",
        "default_strategy": "balanced",
        "max_history_days": 30,
        "debug": False,
        "color_output": True,
    },
    "models": {
        "gpt-4": {
            "name": "GPT-4",
            "max_context": 128000,
            "cost_per_1k_input": 0.03,
            "cost_per_1k_output": 0.06,
            "chars_per_token": 3.5,
        },
        "gpt-4-turbo": {
            "name": "GPT-4 Turbo",
            "max_context": 128000,
            "cost_per_1k_input": 0.01,
            "cost_per_1k_output": 0.03,
            "chars_per_token": 3.5,
        },
        "gpt-4o": {
            "name": "GPT-4o",
            "max_context": 128000,
            "cost_per_1k_input": 0.005,
            "cost_per_1k_output": 0.015,
            "chars_per_token": 3.5,
        },
        "gpt-4o-mini": {
            "name": "GPT-4o Mini",
            "max_context": 128000,
            "cost_per_1k_input": 0.00015,
            "cost_per_1k_output": 0.0006,
            "chars_per_token": 4.0,
        },
        "gpt-3.5-turbo": {
            "name": "GPT-3.5 Turbo",
            "max_context": 16385,
            "cost_per_1k_input": 0.0005,
            "cost_per_1k_output": 0.0015,
            "chars_per_token": 4.0,
        },
        "claude-3-opus": {
            "name": "Claude 3 Opus",
            "max_context": 200000,
            "cost_per_1k_input": 0.015,
            "cost_per_1k_output": 0.075,
            "chars_per_token": 3.5,
        },
        "claude-3.5-sonnet": {
            "name": "Claude 3.5 Sonnet",
            "max_context": 200000,
            "cost_per_1k_input": 0.003,
            "cost_per_1k_output": 0.015,
            "chars_per_token": 3.5,
        },
        "claude-3-haiku": {
            "name": "Claude 3 Haiku",
            "max_context": 200000,
            "cost_per_1k_input": 0.00025,
            "cost_per_1k_output": 0.00125,
            "chars_per_token": 4.0,
        },
        "gemini-1.5-pro": {
            "name": "Gemini 1.5 Pro",
            "max_context": 2097152,
            "cost_per_1k_input": 0.0035,
            "cost_per_1k_output": 0.0105,
            "chars_per_token": 3.5,
        },
        "gemini-1.5-flash": {
            "name": "Gemini 1.5 Flash",
            "max_context": 1048576,
            "cost_per_1k_input": 0.000075,
            "cost_per_1k_output": 0.0003,
            "chars_per_token": 4.0,
        },
        "deepseek-v3": {
            "name": "DeepSeek V3",
            "max_context": 131072,
            "cost_per_1k_input": 0.00027,
            "cost_per_1k_output": 0.0011,
            "chars_per_token": 3.5,
        },
        "deepseek-r1": {
            "name": "DeepSeek R1",
            "max_context": 131072,
            "cost_per_1k_input": 0.00055,
            "cost_per_1k_output": 0.00219,
            "chars_per_token": 3.5,
        },
    },
    "compression": {
        "strategies": {
            "aggressive": {
                "remove_comments": True,
                "remove_blank_lines": True,
                "truncate_long_lines": True,
                "max_line_length": 120,
                "remove_duplicates": True,
                "collapse_whitespace": True,
                "remove_ansi_codes": True,
                "remove_line_numbers": True,
                "semantic_grouping": True,
                "import_dedup": True,
            },
            "balanced": {
                "remove_comments": True,
                "remove_blank_lines": True,
                "truncate_long_lines": False,
                "max_line_length": 500,
                "remove_duplicates": True,
                "collapse_whitespace": False,
                "remove_ansi_codes": True,
                "remove_line_numbers": False,
                "semantic_grouping": True,
                "import_dedup": True,
            },
            "conservative": {
                "remove_comments": False,
                "remove_blank_lines": False,
                "truncate_long_lines": False,
                "max_line_length": 1000,
                "remove_duplicates": True,
                "collapse_whitespace": False,
                "remove_ansi_codes": True,
                "remove_line_numbers": False,
                "semantic_grouping": False,
                "import_dedup": True,
            },
        },
    },
    "rules": {
        "default_patterns": {
            "preserve_code_blocks": True,
            "preserve_urls": True,
            "preserve_file_paths": True,
            "preserve_error_messages": True,
            "preserve_stack_traces": True,
        },
    },
    "history": {
        "enabled": True,
        "max_entries": 10000,
        "storage_path": "~/.tokenforge/history.json",
    },
}


class ConfigManager:
    """Manage TokenForge configuration."""

    def __init__(self, config_path: Optional[str] = None):
        self._config_dir = Path.home() / ".tokenforge"
        self._config_path = Path(config_path) if config_path else self._config_dir / "config.json"
        self._config = self._load_config()

    @property
    def config_path(self) -> str:
        return str(self._config_path)

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if self._config_path.exists():
            try:
                with open(self._config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                # Merge with defaults to ensure all keys exist
                return self._deep_merge(DEFAULT_CONFIG, loaded)
            except (json.JSONDecodeError, IOError):
                return self._deep_merge({}, DEFAULT_CONFIG)
        return self._deep_merge({}, DEFAULT_CONFIG)

    def _deep_merge(self, base: Dict, override: Dict) -> Dict:
        """Deep merge two dictionaries."""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        return result

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key."""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """Set configuration value by dot-notation key."""
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self._save_config()

    def show(self) -> Dict[str, Any]:
        """Return full configuration."""
        return self._config

    def reset(self) -> None:
        """Reset configuration to defaults."""
        self._config = self._deep_merge({}, DEFAULT_CONFIG)
        self._save_config()

    def _save_config(self) -> None:
        """Save configuration to file."""
        self._config_dir.mkdir(parents=True, exist_ok=True)
        with open(self._config_path, "w", encoding="utf-8") as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)

    def get_model_config(self, model: str) -> Dict[str, Any]:
        """Get configuration for a specific model."""
        return self._config.get("models", {}).get(model, self._config["models"]["gpt-4"])

    def get_strategy_config(self, strategy: str) -> Dict[str, Any]:
        """Get configuration for a specific compression strategy."""
        strategies = self._config.get("compression", {}).get("strategies", {})
        return strategies.get(strategy, strategies.get("balanced", {}))

    def get_all_models(self) -> Dict[str, Dict[str, Any]]:
        """Get all model configurations."""
        return self._config.get("models", {})

    def get_history_path(self) -> Path:
        """Get history storage path."""
        path_str = self.get("history.storage_path", "~/.tokenforge/history.json")
        return Path(path_str).expanduser()
