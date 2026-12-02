# Fertilizer Calculator

Command-line tool that estimates fertilizer bags, labor hours, total cost and
nutrient quantities (nitrogen, potassium) for four rectangular lawn sections.
Access is restricted to authorized users.

Started as a course exercise (`limiting_access.py`, kept in the history) and
refactored into a maintainable module.

## What changed in the refactor
- Authentication, calculation and output split into separate functions
- Business constants (bag coverage, prices, labor rate) defined in one place
- Type hints and immutable dataclasses (`User`, `FertilizerReport`)
- Passwords stored as PBKDF2-HMAC-SHA256 hashes with salt; constant-time comparison
- Input validation (non-numeric and negative values rejected)
- pytest suite covering the calculation, edge cases and authentication

## Usage
```bash
python fertilizer_calculator.py
```

Users file (`authorized_users.txt`), one per line: `username,salt$hash,level`.
Generate a hash:

```bash
python -c "from fertilizer_calculator import hash_password; print(hash_password('your-password'))"
```

## Tests
```bash
pip install pytest
pytest
```

## Possible next steps
- Configurable prices via a config file
- Roles/permissions based on the `level` field
- Package with `pyproject.toml` and CI (GitHub Actions)
