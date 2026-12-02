"""Platform-aware application launcher."""

import subprocess

from voxis.config.load_config import ActionConfig
from voxis.actions.actions import ActionResult


class ApplicationAction:
    """Launch the argument list supplied in an action's configuration."""

    def __call__(self, action: ActionConfig) -> ActionResult:
        name = action.parameters.get("name")
        if not isinstance(name, str) or not name.strip():
            return ActionResult(False, "Application action requires a non-empty 'name'.")

        command = action.parameters.get("run_command")
        if (
            not isinstance(command, list)
            or not command
            or any(not isinstance(argument, str) or not argument for argument in command)
        ):
            return ActionResult(
                False,
                "Application action requires a non-empty string list in 'run_command'.",
            )

        try:
            subprocess.Popen(command, shell=False)  # noqa: S603 - executable is explicitly configured.
        except (OSError, ValueError) as exc:
            return ActionResult(False, f"Could not launch '{name}': {exc}")
        return ActionResult(True, f"Started {name}.")
