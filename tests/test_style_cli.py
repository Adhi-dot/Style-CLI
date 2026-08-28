import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from style_cli.database import Base, ClothingItem, Schedule
from style_cli.parser import parse_natural_instruction
from style_cli.recommender import get_recommendation, is_color_compatible
from style_cli.scheduler import set_schedule, get_schedules, parse_date_target

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()

def test_parser_add():
    res = parse_natural_instruction("tambah kaos hitam kasual kategori atasan")
    assert res["intent"] == "add"
    assert res["category"] == "atasan"
    assert res["color"] == "hitam"
    assert res["style"] == "kasual"

def test_parser_recommend():
    res = parse_natural_instruction("rekomendasi outfit formal")
    assert res["intent"] == "recommend"
    assert res["occasion"] == "formal"

def test_parser_list():
    res = parse_natural_instruction("lihat daftar pakaian")
    assert res["intent"] == "list"

def test_parser_delete():
    res = parse_natural_instruction("hapus baju id 3")
    assert res["intent"] == "delete"
    assert res["item_id"] == 3

def test_parser_status():
    res = parse_natural_instruction("cuci baju id 2")
    assert res["intent"] == "status"
    assert res["item_id"] == 2
    assert res["new_status"] == "laundry"

def test_color_compatibility():
    assert is_color_compatible("hitam", "putih") is True
    assert is_color_compatible("merah", "hitam") is True

def test_recommender_engine(db_session):
    # Add items
    item1 = ClothingItem(name="Kaos Putih", category="atasan", color="putih", style="kasual", status="available")
    item2 = ClothingItem(name="Celana Jeans", category="bawahan", color="biru", style="kasual", status="available")
    db_session.add_all([item1, item2])
    db_session.commit()

    outfit, err = get_recommendation(db_session, "kasual")
    assert err is None
    assert outfit is not None
    assert len(outfit["items"]) >= 2

def test_scheduler(db_session):
    date_str = set_schedule(db_session, "besok", "Casual Look", [1, 2])
    schedules = get_schedules(db_session)
    assert len(schedules) == 1
    assert schedules[0].notes == "Outfit: Casual Look"
