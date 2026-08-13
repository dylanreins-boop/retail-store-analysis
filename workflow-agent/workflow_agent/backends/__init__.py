"""Backend protocols and the mock implementations that satisfy them."""

from .base import CRMBackend, DirectoryBackend, TicketingBackend, TimekeepingBackend
from .mocks import DEALS, EMPLOYEES, MockCRM, MockDirectory, MockTimekeeping

__all__ = [
    "CRMBackend",
    "DirectoryBackend",
    "TicketingBackend",
    "TimekeepingBackend",
    "MockCRM",
    "MockDirectory",
    "MockTimekeeping",
    "EMPLOYEES",
    "DEALS",
]
