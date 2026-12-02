"""Pydantic models and loading helpers for command configuration."""

import json
from pathlib import Path
from typing import Any, Literal, Annotated
from textwrap import dedent

from pydantic import BaseModel, ConfigDict, StringConstraints, Field, field_validator, model_validator

normalazied_string = Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=1)]

class ActionConfig(BaseModel):
    """Configuration for one action invocation."""

    model_config = ConfigDict(extra="forbid")

    type: normalazied_string
    parameters: dict[str, Any] = Field(default_factory=dict)


class VoiceConfig(BaseModel):
    """Voice configurations"""

    model_config = ConfigDict(extra="forbid")

    on: Literal["True", "False"]
    stt_model_path: normalazied_string | Path
    device: str | None = None
    wake_phrase: str | None = None


class Command(BaseModel):
    """A named command, its trigger phrases, actions and optional response."""

    model_config = ConfigDict(extra="forbid")

    name: normalazied_string
    triggers: list[normalazied_string]
    actions: list[ActionConfig]
    response: str | None = None

    @field_validator("triggers")
    @classmethod
    def valid_triggers(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values]
        if any(not value for value in cleaned):
            raise ValueError("Trigger phrases cannot be blank.")
        return cleaned


class HandlerConfig(BaseModel):
    """Configuration consumed by the built-in action handlers."""

    model_config = ConfigDict(extra="forbid")

    name: normalazied_string
    file_name: normalazied_string | Path


class Config(BaseModel):
    """Top-Level configuration"""

    model_config = ConfigDict(extra="forbid")

    commands: list[Command]
    voice: VoiceConfig
    action_handlers: dict[normalazied_string, HandlerConfig]

    @model_validator(mode="after")
    def unique_triggers(self) -> "Config":
        seen: dict[str, str] = {}
        for command in self.commands:
            for trigger in command.triggers:
                normalized_trigger = trigger.strip().lower()
                if normalized_trigger in seen:
                    raise ValueError(
                        f"Trigger '{trigger}' is duplicated in commands "
                        f"'{seen[normalized_trigger]}' and '{command.name}'."
                    )
                seen[normalized_trigger] = command.name
        return self


def load_command_config(path: str | Path) -> Config:
    """Load and validate commands from a JSON file."""
    with Path(path).open("r", encoding="utf-8") as config_file:
        data = json.load(config_file)
    return Config.model_validate(data)
