"""
Session management for Bedrock Agent interactions.
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, Optional, Set
from dataclasses import dataclass
from ..config.exceptions import SessionError


@dataclass
class SessionInfo:
    """Information about an active session."""
    session_id: str
    created_at: float
    last_activity: float
    timeout: int
    
    def is_expired(self) -> bool:
        """Check if the session has expired."""
        return time.time() - self.last_activity > self.timeout
    
    def update_activity(self) -> None:
        """Update the last activity timestamp."""
        self.last_activity = time.time()


class BedrockSessionManager:
    """
    Manages Bedrock Agent sessions with timeout handling.
    
    This class handles the lifecycle of agent sessions, including creation,
    timeout management, and cleanup.
    """
    
    def __init__(self, default_timeout: int = 600):
        """
        Initialize the session manager.
        
        Args:
            default_timeout: Default session timeout in seconds (default: 600)
        """
        self.default_timeout = default_timeout
        self.sessions: Dict[str, SessionInfo] = {}
        self.logger = logging.getLogger(__name__)
        self._cleanup_task: Optional[asyncio.Task] = None
        self._running = False
    
    async def start(self) -> None:
        """Start the session manager and cleanup task."""
        if self._running:
            return
        
        self._running = True
        self._cleanup_task = asyncio.create_task(self._cleanup_expired_sessions())
        self.logger.info("Session manager started")
    
    async def stop(self) -> None:
        """Stop the session manager and cleanup task."""
        self._running = False
        
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        # Clean up all sessions
        session_ids = list(self.sessions.keys())
        for session_id in session_ids:
            await self.end_session(session_id)
        
        self.logger.info("Session manager stopped")
    
    async def create_session(self, timeout: Optional[int] = None) -> str:
        """
        Create a new session.
        
        Args:
            timeout: Session timeout in seconds. If None, uses default timeout.
            
        Returns:
            str: The new session ID
        """
        session_id = self._generate_session_id()
        session_timeout = timeout or self.default_timeout
        current_time = time.time()
        
        session_info = SessionInfo(
            session_id=session_id,
            created_at=current_time,
            last_activity=current_time,
            timeout=session_timeout
        )
        
        self.sessions[session_id] = session_info
        
        self.logger.info(
            f"Created session {session_id} with timeout {session_timeout}s"
        )
        
        return session_id
    
    async def end_session(self, session_id: str) -> bool:
        """
        End a session and clean up resources.
        
        Args:
            session_id: The session ID to end
            
        Returns:
            bool: True if session was found and ended, False otherwise
        """
        if session_id in self.sessions:
            session_info = self.sessions.pop(session_id)
            duration = time.time() - session_info.created_at
            
            self.logger.info(
                f"Ended session {session_id} after {duration:.1f}s"
            )
            return True
        else:
            self.logger.warning(f"Attempted to end non-existent session: {session_id}")
            return False
    
    def is_session_active(self, session_id: str) -> bool:
        """
        Check if a session is active (exists and not expired).
        
        Args:
            session_id: The session ID to check
            
        Returns:
            bool: True if session is active, False otherwise
        """
        if session_id not in self.sessions:
            return False
        
        session_info = self.sessions[session_id]
        if session_info.is_expired():
            # Session has expired, remove it
            asyncio.create_task(self.end_session(session_id))
            return False
        
        return True
    
    def update_session_activity(self, session_id: str) -> bool:
        """
        Update the last activity timestamp for a session.
        
        Args:
            session_id: The session ID to update
            
        Returns:
            bool: True if session was found and updated, False otherwise
        """
        if session_id in self.sessions:
            session_info = self.sessions[session_id]
            if not session_info.is_expired():
                session_info.update_activity()
                self.logger.debug(f"Updated activity for session {session_id}")
                return True
            else:
                # Session has expired, remove it
                asyncio.create_task(self.end_session(session_id))
                return False
        
        return False
    
    def get_session_info(self, session_id: str) -> Optional[SessionInfo]:
        """
        Get information about a session.
        
        Args:
            session_id: The session ID
            
        Returns:
            SessionInfo if session exists and is active, None otherwise
        """
        if session_id in self.sessions:
            session_info = self.sessions[session_id]
            if not session_info.is_expired():
                return session_info
            else:
                # Session has expired, remove it
                asyncio.create_task(self.end_session(session_id))
        
        return None
    
    def get_active_sessions(self) -> Set[str]:
        """
        Get all active session IDs.
        
        Returns:
            Set of active session IDs
        """
        active_sessions = set()
        expired_sessions = []
        
        for session_id, session_info in self.sessions.items():
            if session_info.is_expired():
                expired_sessions.append(session_id)
            else:
                active_sessions.add(session_id)
        
        # Clean up expired sessions
        for session_id in expired_sessions:
            asyncio.create_task(self.end_session(session_id))
        
        return active_sessions
    
    def get_session_count(self) -> int:
        """Get the number of active sessions."""
        return len(self.get_active_sessions())
    
    async def _cleanup_expired_sessions(self) -> None:
        """Background task to clean up expired sessions."""
        while self._running:
            try:
                expired_sessions = []
                current_time = time.time()
                
                for session_id, session_info in self.sessions.items():
                    if current_time - session_info.last_activity > session_info.timeout:
                        expired_sessions.append(session_id)
                
                # Clean up expired sessions
                for session_id in expired_sessions:
                    await self.end_session(session_id)
                
                if expired_sessions:
                    self.logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
                
                # Check every 60 seconds
                await asyncio.sleep(60)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in session cleanup task: {e}")
                await asyncio.sleep(60)  # Continue after error
    
    def _generate_session_id(self) -> str:
        """
        Generate a unique session ID.
        
        Returns:
            str: Unique session identifier
        """
        return f"bedrock-session-{uuid.uuid4().hex[:16]}"