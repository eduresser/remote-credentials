try:
    from .google import GoogleRemoteCredentials
except ImportError:
    GoogleRemoteCredentials = None

try:
    from .azure import AzureRemoteCredentials
except ImportError:
    AzureRemoteCredentials = None

__all__ = ["GoogleRemoteCredentials", "AzureRemoteCredentials"]
