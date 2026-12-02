"""Fertilizer calculator with credential-based access control.

Reads authorized users from a file, authenticates the operator, then estimates
fertilizer quantity, labor and cost for four rectangular lawn sections.

Users file format (one user per line)::

    username,salt_hex$pbkdf2_sha256_hex,access_level

Use ``hash_password`` to generate the second field. Passwords are never stored
or compared in plain text.
"""

from __future__ import annotations

import hashlib
import hmac
import math
import os
from dataclasses import dataclass
from getpass import getpass
from pathlib import Path

# --- Business constants (single source of truth) ---------------------------
SQ_FT_PER_BAG = 2000
PRICE_PER_BAG = 27.00
SQ_FT_PER_LABOR_HOUR = 2500
LABOR_RATE_PER_HOUR = 20.00
NITROGEN_LB_PER_BAG = 1.0
POTASSIUM_LB_PER_BAG = 0.125
SECTIONS = ("front", "rear", "left", "right")

_PBKDF2_ITERATIONS = 200_000


@dataclass(frozen=True)
class User:
    username: str
    password_hash: str
    level: int


@dataclass(frozen=True)
class FertilizerReport:
    total_area: float
    bags: int
    hours: int
    fertilizer_cost: float
    labor_cost: float
    nitrogen_lb: float
    potassium_lb: float

    @property
    def total_cost(self) -> float:
        return self.fertilizer_cost + self.labor_cost


# --- Authentication ---------------------------------------------------------
def hash_password(password: str, salt: bytes | None = None) -> str:
    """Return ``salt_hex$hash_hex`` using PBKDF2-HMAC-SHA256."""
    salt = salt if salt is not None else os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, _PBKDF2_ITERATIONS
    )
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Constant-time comparison of a password against a stored hash."""
    try:
        salt_hex, _ = stored.split("$", 1)
        candidate = hash_password(password, bytes.fromhex(salt_hex))
    except ValueError:
        return False
    return hmac.compare_digest(candidate, stored)


def load_users(path: Path) -> list[User]:
    """Parse the users file, skipping blank lines; raise on malformed rows."""
    users: list[User] = []
    for line_no, line in enumerate(path.read_text().splitlines(), start=1):
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 3:
            raise ValueError(f"{path}:{line_no}: expected 3 comma-separated fields")
        users.append(User(parts[0], parts[1], int(parts[2])))
    return users


def authenticate(username: str, password: str, users: list[User]) -> User | None:
    """Return the matching user, or None if the credentials are invalid."""
    for user in users:
        if user.username == username and verify_password(password, user.password_hash):
            return user
    return None


# --- Calculation ------------------------------------------------------------
def calculate_report(dimensions: list[tuple[float, float]]) -> FertilizerReport:
    """Compute quantities and costs from (length, width) pairs in feet."""
    if any(length < 0 or width < 0 for length, width in dimensions):
        raise ValueError("Dimensions must be non-negative.")
    total_area = sum(length * width for length, width in dimensions)
    bags_exact = total_area / SQ_FT_PER_BAG
    bags = math.ceil(bags_exact)
    hours = math.ceil(total_area / SQ_FT_PER_LABOR_HOUR)
    return FertilizerReport(
        total_area=total_area,
        bags=bags,
        hours=hours,
        fertilizer_cost=bags * PRICE_PER_BAG,
        labor_cost=hours * LABOR_RATE_PER_HOUR,
        nitrogen_lb=bags_exact * NITROGEN_LB_PER_BAG,
        potassium_lb=bags_exact * POTASSIUM_LB_PER_BAG,
    )


def format_report(r: FertilizerReport) -> str:
    return "\n".join(
        [
            f"Total area: {int(r.total_area)} sq. feet",
            f"Cost of fertilizer: ${r.fertilizer_cost:.2f}",
            f"Bags of fertilizer required: {r.bags}",
            f"Minimum hours required: {r.hours}",
            f"Cost of labor: ${r.labor_cost:.2f}",
            f"Total cost: ${r.total_cost:.2f}",
            f"Nitrogen applied to soil: {r.nitrogen_lb:.3f} pounds",
            f"Potassium applied to soil: {r.potassium_lb:.3f} pounds",
        ]
    )


# --- CLI --------------------------------------------------------------------
def _prompt_float(label: str) -> float:
    while True:
        try:
            value = float(input(label))
        except ValueError:
            print("Please enter a number.")
            continue
        if value < 0:
            print("Value must be zero or greater.")
            continue
        return value


def main(users_file: Path = Path("authorized_users.txt")) -> None:
    username = input("Please enter your username: ")
    password = getpass("Please enter your password: ")

    if authenticate(username, password, load_users(users_file)) is None:
        print("Invalid credentials. Please try again.")
        return

    print(
        "Welcome to the Fertilizer Calculator! Enter the length and width of "
        "four rectangular sections in feet (numbers only). Enter 0 for any "
        "section you do not have."
    )
    dimensions = [
        (
            _prompt_float(f"Length of the {name} section? "),
            _prompt_float(f"Width of the {name} section? "),
        )
        for name in SECTIONS
    ]
    print(format_report(calculate_report(dimensions)))


if __name__ == "__main__":
    main()
