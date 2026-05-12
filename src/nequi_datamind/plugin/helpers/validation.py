from typing import Any

from nequi_datamind.models import NequiDataMindConfig, NequiDataMindInput


def validate_config(data: Any) -> NequiDataMindConfig:
    """Validate and normalize configuration input into ``NequiDataMindConfig``.

    Args:
        data: Raw configuration input. It can be an existing
            ``NequiDataMindConfig`` instance, a Pydantic-like model exposing
            ``model_dump()``, or a dictionary-like payload.

    Returns:
        A validated ``NequiDataMindConfig`` instance.

    Raises:
        ValidationError: If the input cannot be validated against
            ``NequiDataMindConfig``.

    Examples:
        >>> validate_config({})  # doctest: +SKIP
        NequiDataMindConfig(...)
    """
    if isinstance(data, NequiDataMindConfig):
        return data
    if hasattr(data, "model_dump"):
        return NequiDataMindConfig.model_validate(data.model_dump())
    return NequiDataMindConfig.model_validate(data)


def validate_input(data: Any) -> NequiDataMindInput:
    """Validate and normalize execution input into ``NequiDataMindInput``.

    Args:
        data: Raw input payload. It can be an existing ``NequiDataMindInput``
            instance, a Pydantic-like model exposing ``model_dump()``, or a
            dictionary-like payload.

    Returns:
        A validated ``NequiDataMindInput`` instance.

    Raises:
        ValidationError: If the input cannot be validated against
            ``NequiDataMindInput``.

    Examples:
        >>> validate_input({})  # doctest: +SKIP
        NequiDataMindInput(...)
    """
    if isinstance(data, NequiDataMindInput):
        return data
    if hasattr(data, "model_dump"):
        return NequiDataMindInput.model_validate(data.model_dump())
    return NequiDataMindInput.model_validate(data)
