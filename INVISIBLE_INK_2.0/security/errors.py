"""Exceptions with user-friendly messages for the security module."""


class SecurityModuleError(Exception):
    """Base class. The message is safe to show directly to the user."""


class InvalidImageError(SecurityModuleError):
    """The uploaded file is not a valid or supported image."""


class CapacityError(SecurityModuleError):
    """The payload does not fit inside the selected image."""


class NoHiddenDataError(SecurityModuleError):
    """No Invisible Ink payload could be found in the image."""


class CorruptedPayloadError(SecurityModuleError):
    """A payload was found but its structure is damaged or unsupported."""


class WrongPasswordError(SecurityModuleError):
    """Authentication failed: wrong password or modified data."""


class InvalidInputError(SecurityModuleError):
    """User input (password, message, files) failed validation."""
