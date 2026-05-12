from typing import Any

from data_products.models import DataProductsConfig, DataProductsInput


def validate_config(data: Any) -> DataProductsConfig:
    """Validate and normalize configuration input into ``DataProductsConfig``.

    Args:
        data: Raw configuration input. It can be an existing
            ``DataProductsConfig`` instance, a Pydantic-like model exposing
            ``model_dump()``, or a dictionary-like payload.

    Returns:
        A validated ``DataProductsConfig`` instance.

    Raises:
        ValidationError: If the input cannot be validated against
            ``DataProductsConfig``.

    Examples:
        >>> validate_config({})  # doctest: +SKIP
        DataProductsConfig(...)
    """
    if isinstance(data, DataProductsConfig):
        return data
    if hasattr(data, "model_dump"):
        return DataProductsConfig.model_validate(data.model_dump())
    return DataProductsConfig.model_validate(data)


def validate_input(data: Any) -> DataProductsInput:
    """Validate and normalize execution input into ``DataProductsInput``.

    Args:
        data: Raw input payload. It can be an existing ``DataProductsInput``
            instance, a Pydantic-like model exposing ``model_dump()``, or a
            dictionary-like payload.

    Returns:
        A validated ``DataProductsInput`` instance.

    Raises:
        ValidationError: If the input cannot be validated against
            ``DataProductsInput``.

    Examples:
        >>> validate_input({})  # doctest: +SKIP
        DataProductsInput(...)
    """
    if isinstance(data, DataProductsInput):
        return data
    if hasattr(data, "model_dump"):
        return DataProductsInput.model_validate(data.model_dump())
    return DataProductsInput.model_validate(data)
