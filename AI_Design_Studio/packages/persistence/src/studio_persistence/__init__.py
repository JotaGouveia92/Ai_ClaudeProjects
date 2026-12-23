"""Tenant-scoped database access. There is no way to get a connection without a scope."""

from psycopg import DataError as InvalidDataError

from studio_persistence.database import (
    Database,
    PrivilegedRoleError,
    UserScope,
    WorkerScope,
    refuse_privileged_role,
)

__all__ = [
    "Database",
    "InvalidDataError",
    "PrivilegedRoleError",
    "UserScope",
    "WorkerScope",
    "refuse_privileged_role",
]
