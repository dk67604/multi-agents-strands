"""Session management setup for conversation persistence."""

import os
from typing import Optional

from strands.session.file_session_manager import FileSessionManager


def create_session_manager(session_id: str, storage_dir: Optional[str] = None) -> FileSessionManager:
    """Create a file-based session manager for conversation persistence.

    Args:
        session_id: Unique identifier for the session
        storage_dir: Optional directory for session storage (defaults to temp dir)

    Returns:
        Configured FileSessionManager instance
    """
    if storage_dir is None:
        # Use environment variable or default to ./sessions
        storage_dir = os.getenv("SESSIONS_STORAGE_DIR", "./sessions")

    return FileSessionManager(session_id=session_id, storage_dir=storage_dir)

