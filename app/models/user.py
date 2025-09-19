"""
User model with proper type hints and validation
"""
from typing import Optional
from dataclasses import dataclass

@dataclass
class User:
    """
    User model class for storing user information.
    """
    id: str
    name: str
    department: Optional[str] = None
    role: Optional[str] = None
    
    def __post_init__(self):
        """Validate user data after initialization"""
        if not self.id or not self.id.strip():
            raise ValueError("User ID cannot be empty")
        if not self.name or not self.name.strip():
            raise ValueError("User name cannot be empty")
        
        # Clean up strings
        self.id = self.id.strip()
        self.name = self.name.strip()
        if self.department:
            self.department = self.department.strip()
        if self.role:
            self.role = self.role.strip()

    def get_greeting(self) -> str:
        """
        Return a greeting message for the user.

        Returns:
            str: Greeting message
        """
        if self.department and self.role:
            return f"Hello {self.name}, {self.role} from {self.department} department!"
        elif self.department:
            return f"Hello {self.name} from {self.department} department!"
        else:
            return f"Hello {self.name}!"
    
    def get_display_info(self) -> str:
        """
        Get formatted display information for the user.
        
        Returns:
            str: Formatted user information
        """
        info = f"ID: {self.id}, Name: {self.name}"
        if self.department:
            info += f", Department: {self.department}"
        if self.role:
            info += f", Role: {self.role}"
        return info

