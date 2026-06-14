"""
Custom Exceptions
"""


class SynoAIException(Exception):
    """Base exception for Syno AI."""
    def __init__(self, message: str, code: str = "SYNO_AI_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class DataUploadException(SynoAIException):
    """Exception raised when data upload fails."""
    def __init__(self, message: str):
        super().__init__(message, "DATA_UPLOAD_ERROR")


class DataCleaningException(SynoAIException):
    """Exception raised when data cleaning fails."""
    def __init__(self, message: str):
        super().__init__(message, "DATA_CLEANING_ERROR")


class DataFormatException(SynoAIException):
    """Exception raised when data formatting fails."""
    def __init__(self, message: str):
        super().__init__(message, "DATA_FORMAT_ERROR")


class SyntheticDataException(SynoAIException):
    """Exception raised when synthetic data generation fails."""
    def __init__(self, message: str):
        super().__init__(message, "SYNTHETIC_DATA_ERROR")


class SessionException(SynoAIException):
    """Exception raised when session management fails."""
    def __init__(self, message: str):
        super().__init__(message, "SESSION_ERROR")


class IntentParseException(SynoAIException):
    """Exception raised when intent parsing fails."""
    def __init__(self, message: str):
        super().__init__(message, "INTENT_PARSE_ERROR")


class ExportException(SynoAIException):
    """Exception raised when data export fails."""
    def __init__(self, message: str):
        super().__init__(message, "EXPORT_ERROR")
