"""Exceptions for the AI module (messages are safe to show to the user)."""


class AIModuleError(Exception):
    """Base class for AI-module errors."""


class DatasetError(AIModuleError):
    """The dataset is missing, invalid or too small."""


class ModelNotTrainedError(AIModuleError):
    """The requested model has not been trained yet."""


class TensorFlowUnavailableError(AIModuleError):
    """TensorFlow is not installed or cannot be imported."""
