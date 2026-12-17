"""
BharatGov AI - Admin Routes for Managing Job Notifications

Admin interface for creating, updating, and deleting job notifications.
"""

from datetime import date, datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from loguru import logger
from pydantic import BaseModel, Field
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_active_user
from app.core.database import JobNotification, User, get_db_session


router = APIRouter()


# =============================================================================
# Pydantic Models
# =============================================================================

class JobNotificationCreate(BaseModel):
    """Schema for creating a new job notification."""
    notification_id: str = Field(..., description="Unique notification ID (e.g., notif_ssc_cgl_2026)")
    title: str = Field(..., description="Job title")
    organization: str = Field(..., description="Recruiting organization")
    advt_no: str = Field(..., description="Advertisement number")
    board_type: str = Field(..., description="latest_jobs, admit_card, result, answer_key, upcoming")
    sector: str = Field(..., description="Job sector")
    state: str = Field(..., description="State or All India")
    qualification_level: str = Field(..., description="Qualification level")
    qualification_label: str = Field(..., description="Human-readable qualification")
    vacancies: Optional[int] = Field(None, description="Total vacancies")
    vacancy_breakdown: dict = Field(..., description="Category-wise breakdown")
    min_age: int = Field(..., description="Minimum age")
    max_age: int = Field(..., description="Maximum age")
    fee: dict = Field(..., description="Application fee structure")
    pay_scale: str = Field(..., description="Pay scale/salary")
    start_date: str = Field(..., description="Application start date (YYYY-MM-DD)")
    last_date: str = Field(..., description="Application last date (YYYY-MM-DD)")
    exam_date: Optional[str] = Field(None, description="Exam date (YYYY-MM-DD)")
    selection_stages: List[str] = Field(..., description="Selection process stages")
    highlights: List[str] = Field(..., description="Key highlights")
    official_url: str = Field(..., description="Official notification URL")
    is_new: bool = Field(False, description="Mark as NEW")
    is_expired: bool = Field(False, description="Mark as expired")
    physical_required: bool = Field(False, description="Physical test required")


class JobNotificationUpdate(BaseModel):
    """Schema for updating an existing job notification."""
    title: Optional[str] = None
    organization: Optional[str] = None
    advt_no: Optional[str] = None
    board_type: Optional[str] = None
    sector: Optional[str] = None
    state: Optional[str] = None
    qualification_level: Optional[str] = None
    qualification_label: Optional[str] = None
    vacancies: Optional[int] = None
    vacancy_breakdown: Optional[dict] = None
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    fee: Optional[dict] = None
    pay_scale: Optional[str] = None
    start_date: Optional[str] = None
    last_date: Optional[str] = None
    exam_date: Optional[str] = None
    selection_stages: Optional[List[str]] = None
    highlights: Optional[List[str]] = None
    official_url: Optional[str] = None
    is_new: Optional[bool] = None
    is_expired: Optional[bool] = None
    physical_required: Optional[bool] = None


class JobNotificationResponse(BaseModel):
    """Response schema for job notification."""
    id: int
    notification_id: str
    title: str
    organization: str
    board_type: str
    sector: str
    state: str
    vacancies: Optional[int]
    start_date: str
    last_date: str
    is_new: bool
    is_expired: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


# =============================================================================
# Admin Routes
# =============================================================================

@router.post("/notifications", response_model=JobNotificationResponse, status_code=201)
async def create_job_notification(
    data: JobNotificationCreate = Body(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Create a new job notification (Admin only).
    
    **Permissions:** Requires authenticated user (TODO: add admin role check)
    """
    try:
        # Check if notification_id already exists
        result = await db.execute(
            select(JobNotification).where(JobNotification.notification_id == data.notification_id)
        )
        existing = result.scalar_one_or_none()
        if existing:
            raise HTTPException(status_code=400, detail=f"Notification ID '{data.notification_id}' already exists")
        
        # Create new notification
        notification = JobNotification(
            notification_id=data.notification_id,
            title=data.title,
            organization=data.organization,
            advt_no=data.advt_no,
            board_type=data.board_type,
            sector=data.sector,
            state=data.state,
            qualification_level=data.qualification_level,
            qualification_label=data.qualification_label,
            vacancies=data.vacancies,
            vacancy_breakdown=data.vacancy_breakdown,
            min_age=data.min_age,
            max_age=data.max_age,
            fee=data.fee,
            pay_scale=data.pay_scale,
            start_date=data.start_date,
            last_date=data.last_date,
            exam_date=data.exam_date,
            selection_stages=data.selection_stages,
            highlights=data.highlights,
            official_url=data.official_url,
            is_new=data.is_new,
            is_expired=data.is_expired,
            physical_required=data.physical_required,
            created_by=current_user.id,
        )
        
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        
        logger.info(f"Admin user {current_user.email} created notification: {data.notification_id}")
        return notification
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating job notification: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create job notification")


@router.get("/notifications", response_model=List[JobNotificationResponse])
async def list_job_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    organization: Optional[str] = Query(None),
    board_type: Optional[str] = Query(None),
    is_expired: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db_session),
):
    """
    List all job notifications with optional filters (Public endpoint).
    
    **Filters:**
    - organization: Filter by organization name
    - board_type: Filter by board type (latest_jobs, admit_card, etc.)
    - is_expired: Filter by expiration status
    """
    try:
        query = select(JobNotification)
        
        if organization:
            query = query.where(JobNotification.organization.ilike(f"%{organization}%"))
        if board_type:
            query = query.where(JobNotification.board_type == board_type)
        if is_expired is not None:
            query = query.where(JobNotification.is_expired == is_expired)
        
        query = query.order_by(JobNotification.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        notifications = result.scalars().all()
        
        return notifications
        
    except Exception as e:
        logger.error(f"Error listing job notifications: {e}")
        raise HTTPException(status_code=500, detail="Failed to list job notifications")


@router.get("/notifications/{notification_id}", response_model=JobNotificationResponse)
async def get_job_notification(
    notification_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    """Get a single job notification by ID (Public endpoint)."""
    try:
        result = await db.execute(
            select(JobNotification).where(JobNotification.notification_id == notification_id)
        )
        notification = result.scalar_one_or_none()
        
        if not notification:
            raise HTTPException(status_code=404, detail="Job notification not found")
        
        return notification
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job notification: {e}")
        raise HTTPException(status_code=500, detail="Failed to get job notification")


@router.patch("/notifications/{notification_id}", response_model=JobNotificationResponse)
async def update_job_notification(
    notification_id: str,
    data: JobNotificationUpdate = Body(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Update an existing job notification (Admin only).
    
    **Permissions:** Requires authenticated user (TODO: add admin role check)
    """
    try:
        result = await db.execute(
            select(JobNotification).where(JobNotification.notification_id == notification_id)
        )
        notification = result.scalar_one_or_none()
        
        if not notification:
            raise HTTPException(status_code=404, detail="Job notification not found")
        
        # Update only provided fields
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(notification, field, value)
        
        notification.updated_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(notification)
        
        logger.info(f"Admin user {current_user.email} updated notification: {notification_id}")
        return notification
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating job notification: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to update job notification")


@router.delete("/notifications/{notification_id}")
async def delete_job_notification(
    notification_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Delete a job notification (Admin only).
    
    **Permissions:** Requires authenticated user (TODO: add admin role check)
    """
    try:
        result = await db.execute(
            select(JobNotification).where(JobNotification.notification_id == notification_id)
        )
        notification = result.scalar_one_or_none()
        
        if not notification:
            raise HTTPException(status_code=404, detail="Job notification not found")
        
        await db.delete(notification)
        await db.commit()
        
        logger.info(f"Admin user {current_user.email} deleted notification: {notification_id}")
        return {"message": f"Job notification '{notification_id}' deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting job notification: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to delete job notification")


@router.post("/notifications/{notification_id}/mark-expired")
async def mark_notification_expired(
    notification_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Mark a job notification as expired (Admin only).
    
    **Permissions:** Requires authenticated user (TODO: add admin role check)
    """
    try:
        result = await db.execute(
            select(JobNotification).where(JobNotification.notification_id == notification_id)
        )
        notification = result.scalar_one_or_none()
        
        if not notification:
            raise HTTPException(status_code=404, detail="Job notification not found")
        
        notification.is_expired = True
        notification.updated_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(notification)
        
        logger.info(f"Admin user {current_user.email} marked notification as expired: {notification_id}")
        return {"message": f"Notification '{notification_id}' marked as expired", "notification": notification}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marking notification expired: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to mark notification as expired")


@router.post("/notifications/bulk-import")
async def bulk_import_notifications(
    notifications: List[JobNotificationCreate] = Body(...),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db_session),
):
    """
    Bulk import job notifications (Admin only).
    
    **Permissions:** Requires authenticated user (TODO: add admin role check)
    
    Returns: Number of notifications imported successfully
    """
    try:
        imported_count = 0
        skipped_count = 0
        
        for data in notifications:
            # Check if notification already exists
            result = await db.execute(
                select(JobNotification).where(JobNotification.notification_id == data.notification_id)
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                skipped_count += 1
                continue
            
            # Create new notification
            notification = JobNotification(
                notification_id=data.notification_id,
                title=data.title,
                organization=data.organization,
                advt_no=data.advt_no,
                board_type=data.board_type,
                sector=data.sector,
                state=data.state,
                qualification_level=data.qualification_level,
                qualification_label=data.qualification_label,
                vacancies=data.vacancies,
                vacancy_breakdown=data.vacancy_breakdown,
                min_age=data.min_age,
                max_age=data.max_age,
                fee=data.fee,
                pay_scale=data.pay_scale,
                start_date=data.start_date,
                last_date=data.last_date,
                exam_date=data.exam_date,
                selection_stages=data.selection_stages,
                highlights=data.highlights,
                official_url=data.official_url,
                is_new=data.is_new,
                is_expired=data.is_expired,
                physical_required=data.physical_required,
                created_by=current_user.id,
            )
            
            db.add(notification)
            imported_count += 1
        
        await db.commit()
        
        logger.info(f"Admin user {current_user.email} bulk imported {imported_count} notifications (skipped {skipped_count})")
        return {
            "message": f"Bulk import completed",
            "imported": imported_count,
            "skipped": skipped_count,
            "total": len(notifications)
        }
        
    except Exception as e:
        logger.error(f"Error bulk importing notifications: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to bulk import notifications")
