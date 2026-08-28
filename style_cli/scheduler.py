from sqlalchemy.orm import Session
from .database import Schedule, ClothingItem
from datetime import datetime, timedelta

def parse_date_target(target: str) -> str:
    """Convert relative date keywords (hari ini, besok, lusa) to YYYY-MM-DD string."""
    today = datetime.now()
    target_lower = target.lower().strip()
    if target_lower in ["besok", "tomorrow"]:
        target_date = today + timedelta(days=1)
    elif target_lower in ["lusa"]:
        target_date = today + timedelta(days=2)
    else:
        # Default to today if not a valid YYYY-MM-DD format
        try:
            datetime.strptime(target_lower, "%Y-%m-%d")
            return target_lower
        except ValueError:
            target_date = today
    return target_date.strftime("%Y-%m-%d")

def set_schedule(session: Session, date_target: str, outfit_name: str, item_ids: list):
    date_str = parse_date_target(date_target)

    # Check if schedule exists for date
    existing = session.query(Schedule).filter(Schedule.date == date_str).first()

    if existing:
        existing.notes = f"Outfit: {outfit_name}"
    else:
        new_sched = Schedule(date=date_str, outfit_id=1, notes=f"Outfit: {outfit_name}")
        session.add(new_sched)

    # Update last_worn for items
    today_str = datetime.now().strftime("%Y-%m-%d")
    for item_id in item_ids:
        item = session.query(ClothingItem).filter(ClothingItem.id == item_id).first()
        if item:
            item.last_worn = today_str

    session.commit()
    return date_str

def get_schedules(session: Session):
    return session.query(Schedule).order_by(Schedule.date.asc()).all()

def delete_schedule(session: Session, schedule_id: int) -> bool:
    sched = session.query(Schedule).filter(Schedule.id == schedule_id).first()
    if sched:
        session.delete(sched)
        session.commit()
        return True
    return False

