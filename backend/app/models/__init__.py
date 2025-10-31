# Import all models to ensure they are registered with SQLAlchemy
from app.models.user import User, UserRole
from app.models.device import Device, DeviceVersion, DeviceFile, DeviceStatus
from app.models.ticket import Ticket, TicketAttachment, ActivityLog, TicketType, TicketStatus, TicketPriority

__all__ = [
    "User",
    "UserRole",
    "Device",
    "DeviceVersion",
    "DeviceFile",
    "DeviceStatus",
    "Ticket",
    "TicketAttachment",
    "ActivityLog",
    "TicketType",
    "TicketStatus",
    "TicketPriority",
]

