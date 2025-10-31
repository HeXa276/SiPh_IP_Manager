from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pathlib import Path
from app.core.database import get_db
from app.core.security import (
    get_current_user,
    require_team_leader,
)
from app.models.user import User
from app.models.device import Device, DeviceVersion
from app.models.ticket import Ticket, TicketAttachment, TicketType, TicketStatus, TicketPriority
from app.schemas.ticket import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
    TicketReview,
    TicketAttachmentResponse,
)
from app.core.config import settings
from app.utils import log_activity, get_file_mime_type

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("", response_model=List[TicketResponse])
async def list_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: Optional[TicketStatus] = Query(None, alias="status"),
    ticket_type: Optional[TicketType] = Query(None),
    device_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get list of tickets with filtering"""
    query = db.query(Ticket)
    
    # Filter by user role
    if current_user.role != "team_leader":
        # Non-team leaders can only see their own tickets
        query = query.filter(Ticket.requester_id == current_user.id)
    
    # Apply filters
    if status_filter:
        query = query.filter(Ticket.status == status_filter)
    
    if ticket_type:
        query = query.filter(Ticket.ticket_type == ticket_type)
    
    if device_id:
        query = query.filter(Ticket.device_id == device_id)
    
    # Get tickets
    tickets = (
        query.order_by(Ticket.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return tickets


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get ticket details by ID"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions: users can only see their own tickets, team leaders can see all
    if ticket.requester_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own tickets"
        )
    
    return ticket


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new ticket"""
    # Verify device exists
    device = db.query(Device).filter(Device.id == ticket_data.device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Verify device version if provided
    if ticket_data.device_version_id:
        version = (
            db.query(DeviceVersion)
            .filter(DeviceVersion.id == ticket_data.device_version_id)
            .first()
        )
        if not version or version.device_id != ticket_data.device_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Device version not found"
            )
    
    # Create ticket
    ticket = Ticket(
        device_id=ticket_data.device_id,
        device_version_id=ticket_data.device_version_id,
        requester_id=current_user.id,
        ticket_type=ticket_data.ticket_type,
        title=ticket_data.title,
        description=ticket_data.description,
        priority=ticket_data.priority,
        status=TicketStatus.PENDING,
    )
    
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="create_ticket",
        resource_type="ticket",
        resource_id=ticket.id,
        details=f"Ticket type: {ticket_data.ticket_type}, Device: {device.name}",
        ip_address=None,
    )
    
    return ticket


@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update ticket information"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions: only requester can update, and only if pending
    if ticket.requester_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ticket requester can update ticket"
        )
    
    if ticket.status != TicketStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only update pending tickets"
        )
    
    # Update fields
    if ticket_data.title is not None:
        ticket.title = ticket_data.title
    
    if ticket_data.description is not None:
        ticket.description = ticket_data.description
    
    if ticket_data.priority is not None:
        ticket.priority = ticket_data.priority
    
    db.commit()
    db.refresh(ticket)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="update_ticket",
        resource_type="ticket",
        resource_id=ticket.id,
        ip_address=None,
    )
    
    return ticket


@router.post("/{ticket_id}/cancel", response_model=TicketResponse)
async def cancel_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cancel a ticket"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions: only requester can cancel
    if ticket.requester_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ticket requester can cancel ticket"
        )
    
    if ticket.status != TicketStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only cancel pending tickets"
        )
    
    ticket.status = TicketStatus.CANCELLED
    db.commit()
    db.refresh(ticket)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="cancel_ticket",
        resource_type="ticket",
        resource_id=ticket.id,
        ip_address=None,
    )
    
    return ticket


@router.post("/{ticket_id}/approve", response_model=TicketResponse)
async def approve_ticket(
    ticket_id: int,
    review_data: TicketReview,
    current_user: User = Depends(require_team_leader),
    db: Session = Depends(get_db),
):
    """Approve a ticket (team leader only)"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    if ticket.status != TicketStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket must be in pending status"
        )
    
    if not review_data.approve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Use reject endpoint to reject tickets"
        )
    
    # Update ticket status
    ticket.status = TicketStatus.APPROVED
    ticket.reviewed_by = current_user.id
    from datetime import datetime
    ticket.reviewed_at = datetime.utcnow()
    if review_data.comment:
        ticket.review_comment = review_data.comment
    
    db.commit()
    db.refresh(ticket)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="approve_ticket",
        resource_type="ticket",
        resource_id=ticket.id,
        details=f"Review comment: {review_data.comment}" if review_data.comment else None,
        ip_address=None,
    )
    
    return ticket


@router.post("/{ticket_id}/reject", response_model=TicketResponse)
async def reject_ticket(
    ticket_id: int,
    review_data: TicketReview,
    current_user: User = Depends(require_team_leader),
    db: Session = Depends(get_db),
):
    """Reject a ticket (team leader only)"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    if ticket.status != TicketStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket must be in pending status"
        )
    
    if review_data.approve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Use approve endpoint to approve tickets"
        )
    
    if not review_data.comment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rejection comment is required"
        )
    
    # Update ticket status
    ticket.status = TicketStatus.REJECTED
    ticket.reviewed_by = current_user.id
    from datetime import datetime
    ticket.reviewed_at = datetime.utcnow()
    ticket.review_comment = review_data.comment
    
    db.commit()
    db.refresh(ticket)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="reject_ticket",
        resource_type="ticket",
        resource_id=ticket.id,
        details=f"Rejection comment: {review_data.comment}",
        ip_address=None,
    )
    
    return ticket


@router.post("/{ticket_id}/attachments", response_model=TicketAttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_ticket_attachment(
    ticket_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload an attachment to a ticket"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions: only requester can upload attachments
    if ticket.requester_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ticket requester can upload attachments"
        )
    
    if ticket.status != TicketStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only upload attachments to pending tickets"
        )
    
    # Save file
    from app.services.file_service import file_storage_service
    file_content = await file.read()
    
    # Create storage path for ticket attachments
    storage_path = Path(settings.STORAGE_PATH) / "tickets" / str(ticket_id)
    storage_path.mkdir(parents=True, exist_ok=True)
    
    file_path = storage_path / file.filename
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    # Create database record
    attachment = TicketAttachment(
        ticket_id=ticket_id,
        file_name=file.filename,
        file_path=str(file_path),
    )
    
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    
    # Log activity
    log_activity(
        db=db,
        user_id=current_user.id,
        action_type="upload_ticket_attachment",
        resource_type="ticket_attachment",
        resource_id=attachment.id,
        details=f"File: {file.filename}",
        ip_address=None,
    )
    
    return attachment


@router.get("/{ticket_id}/attachments", response_model=List[TicketAttachmentResponse])
async def list_ticket_attachments(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get list of attachments for a ticket"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check permissions
    if ticket.requester_id != current_user.id and current_user.role != "team_leader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view attachments of your own tickets"
        )
    
    attachments = db.query(TicketAttachment).filter(
        TicketAttachment.ticket_id == ticket_id
    ).all()
    
    return attachments

