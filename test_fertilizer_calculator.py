import pytest

from fertilizer_calculator import (
    User, authenticate, calculate_report, hash_password, load_users, verify_password,
)


def test_report_matches_original_script_logic():
    r = calculate_report([(50, 40), (0, 0), (30, 20), (10, 10)])  # 2700 sq ft
    assert r.total_area == 2700
    assert r.bags == 2 and r.hours == 2
    assert r.fertilizer_cost == 54 and r.labor_cost == 40 and r.total_cost == 94
    assert r.nitrogen_lb == pytest.approx(1.35)
    assert r.potassium_lb == pytest.approx(0.16875)


def test_zero_area_needs_nothing():
    r = calculate_report([(0, 0)] * 4)
    assert (r.bags, r.hours, r.total_cost) == (0, 0, 0)


def test_negative_dimensions_rejected():
    with pytest.raises(ValueError):
        calculate_report([(-1, 5)])


def test_password_hashing_roundtrip():
    stored = hash_password("s3cret")
    assert verify_password("s3cret", stored)
    assert not verify_password("wrong", stored)
    assert not verify_password("s3cret", "malformed")


def test_authenticate_and_load_users(tmp_path):
    f = tmp_path / "users.txt"
    f.write_text(f"ana,{hash_password('pw')},2\n\nluis,{hash_password('x')},1\n")
    users = load_users(f)
    assert authenticate("ana", "pw", users) == User("ana", users[0].password_hash, 2)
    assert authenticate("ana", "bad", users) is None
    assert authenticate("nobody", "pw", users) is None


def test_malformed_users_file(tmp_path):
    f = tmp_path / "users.txt"
    f.write_text("only,two\n")
    with pytest.raises(ValueError):
        load_users(f)
