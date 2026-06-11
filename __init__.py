"""
Piccasso — Cadence global image + bootstrap service.

from picasso import generate, janitor, account_setup
res = generate(prompt="...", agent=True)
janitor(max_age_minutes=90, delete=True)
info = account_setup(business="GhostCo", email_user="ops")
"""
from .picasso import generate, janitor, account_setup, GenResult  # re-export

__all__ = ["generate", "janitor", "account_setup", "GenResult"]
__version__ = "0.1.0-cadence"