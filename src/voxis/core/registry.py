"""Registry for action handlers."""

from importlib import import_module

from voxis.config.load_config import Command, Config
from voxis.actions.actions import ActionHandler

class Registry:
    """Register all of the actions."""

    def __init__(self, config: Config) -> None:
        self._config = config
        self._trigger_map = {
            trigger: command
            for command in self._config.commands
            for trigger in command.triggers
        }
        self._handlers = {}

        for action_type, handler_config in config.action_handlers.items():
            module_name = handler_config.file_name
            module = import_module(f"voxis.actions.{module_name}")
            handler_class = getattr(module, handler_config.name)
            self._handlers[action_type] = handler_class()

    def resolve(self, text: str) -> Command | None:
        """Return the command with an exact normalized trigger, if any."""
        return self._trigger_map.get(text.strip().lower())

    def get(self, action_type: str) -> ActionHandler | None:
        """Return the handler registered for an action type."""
        return self._handlers.get(action_type)
