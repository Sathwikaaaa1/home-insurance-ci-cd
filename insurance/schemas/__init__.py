from .policy import PolicyCreate, PolicyDetail, PolicyRead
from .registration import (
    HomeCreate,
    HomeownerCreate,
    HomeownerRead,
    HomeownerSummary,
    HomeRead,
)

__all__ = [
    "HomeownerCreate",
    "HomeownerRead",
    "HomeownerSummary",
    "HomeCreate",
    "HomeRead",
    "PolicyCreate",
    "PolicyRead",
    "PolicyDetail",
]

#schemas - describe what your API requets and responses should look like