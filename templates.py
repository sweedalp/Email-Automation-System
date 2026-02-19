"""
Email templates module for structured email generation.
Provides template management and validation.
"""

from dataclasses import dataclass
from typing import Dict, Optional, List
from enum import Enum
import re


class EmailType(Enum):
    """Supported email types."""
    WELCOME = "welcome"
    FOLLOW_UP = "follow_up"
    REMINDER = "reminder"
    ANNOUNCEMENT = "announcement"
    NEWSLETTER = "newsletter"
    SUPPORT = "support"
    PROMOTIONAL = "promotional"
    CUSTOM = "custom"


class EmailFormat(Enum):
    """Supported email formats."""
    PLAIN = "plain"
    HTML = "html"
    MARKDOWN = "markdown"


@dataclass
class EmailTemplate:
    """Email template structure."""
    name: str
    email_type: EmailType
    format: EmailFormat
    prompt_template: str
    required_fields: List[str]
    optional_fields: List[str] = None
    
    def __post_init__(self):
        if self.optional_fields is None:
            self.optional_fields = []
    
    def validate_fields(self, fields: Dict[str, str]) -> tuple[bool, Optional[str]]:
        """Validate that all required fields are present."""
        missing = [f for f in self.required_fields if f not in fields]
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"
        return True, None
    
    def render_prompt(self, **kwargs) -> str:
        """Render the template with provided values."""
        try:
            return self.prompt_template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"Missing template variable: {e}")


class TemplateManager:
    """Manages email templates."""
    
    def __init__(self):
        self.templates: Dict[str, EmailTemplate] = {}
        self._load_default_templates()
    
    def _load_default_templates(self):
        """Load default email templates."""
        
        # Welcome Email Template
        self.add_template(EmailTemplate(
            name="welcome",
            email_type=EmailType.WELCOME,
            format=EmailFormat.HTML,
            prompt_template=(
                "Generate a professional welcome email for a new user.\n"
                "Company: {company_name}\n"
                "User Name: {user_name}\n"
                "Product/Service: {product}\n"
                "Tone: {tone}\n\n"
                "The email should:\n"
                "- Welcome the user warmly\n"
                "- Briefly introduce {product}\n"
                "- Include a clear call-to-action\n"
                "- Be formatted in HTML\n"
                "- Be professional and engaging\n"
                "- Include a subject line"
            ),
            required_fields=["company_name", "user_name", "product"],
            optional_fields=["tone", "additional_info"]
        ))
        
        # Follow-up Email Template
        self.add_template(EmailTemplate(
            name="follow_up",
            email_type=EmailType.FOLLOW_UP,
            format=EmailFormat.PLAIN,
            prompt_template=(
                "Generate a professional follow-up email.\n"
                "Context: {context}\n"
                "Recipient: {recipient_name}\n"
                "Previous Interaction: {previous_interaction}\n"
                "Purpose: {purpose}\n\n"
                "The email should:\n"
                "- Reference the previous interaction\n"
                "- Be concise and respectful\n"
                "- Have a clear purpose\n"
                "- Include next steps if applicable\n"
                "- Include a subject line"
            ),
            required_fields=["context", "recipient_name", "purpose"],
            optional_fields=["previous_interaction", "deadline"]
        ))
        
        # Reminder Email Template
        self.add_template(EmailTemplate(
            name="reminder",
            email_type=EmailType.REMINDER,
            format=EmailFormat.PLAIN,
            prompt_template=(
                "Generate a friendly reminder email.\n"
                "Event/Task: {event}\n"
                "Date/Time: {datetime}\n"
                "Recipient: {recipient_name}\n"
                "Additional Details: {details}\n\n"
                "The email should:\n"
                "- Be polite and friendly\n"
                "- Clearly state what needs to be remembered\n"
                "- Include relevant dates and times\n"
                "- Provide any necessary actions\n"
                "- Include a subject line"
            ),
            required_fields=["event", "datetime", "recipient_name"],
            optional_fields=["details", "location"]
        ))
        
        # Announcement Email Template
        self.add_template(EmailTemplate(
            name="announcement",
            email_type=EmailType.ANNOUNCEMENT,
            format=EmailFormat.HTML,
            prompt_template=(
                "Generate a professional announcement email.\n"
                "Company: {company_name}\n"
                "Announcement: {announcement}\n"
                "Effective Date: {effective_date}\n"
                "Impact: {impact}\n\n"
                "The email should:\n"
                "- Clearly communicate the announcement\n"
                "- Be formatted in HTML\n"
                "- Explain the impact or benefits\n"
                "- Be professional yet approachable\n"
                "- Include a subject line"
            ),
            required_fields=["company_name", "announcement"],
            optional_fields=["effective_date", "impact", "contact_info"]
        ))
        
        # Support Email Template
        self.add_template(EmailTemplate(
            name="support",
            email_type=EmailType.SUPPORT,
            format=EmailFormat.PLAIN,
            prompt_template=(
                "Generate a helpful support response email.\n"
                "Customer Name: {customer_name}\n"
                "Issue: {issue}\n"
                "Solution: {solution}\n"
                "Ticket Number: {ticket_number}\n\n"
                "The email should:\n"
                "- Address the customer by name\n"
                "- Acknowledge the issue\n"
                "- Provide clear solution steps\n"
                "- Offer additional help\n"
                "- Be empathetic and professional\n"
                "- Include a subject line"
            ),
            required_fields=["customer_name", "issue", "solution"],
            optional_fields=["ticket_number", "additional_resources"]
        ))
    
    def add_template(self, template: EmailTemplate):
        """Add a new template."""
        self.templates[template.name] = template
    
    def get_template(self, name: str) -> Optional[EmailTemplate]:
        """Get a template by name."""
        return self.templates.get(name)
    
    def list_templates(self) -> List[str]:
        """List all available template names."""
        return list(self.templates.keys())
    
    def validate_content(self, content: str, format_type: EmailFormat) -> tuple[bool, Optional[str]]:
        """Validate email content based on format."""
        if not content or not content.strip():
            return False, "Email content is empty"
        
        # Check for subject line
        if "Subject:" not in content and "subject:" not in content.lower()[:200]:
            return False, "Email must include a subject line"
        
        # Format-specific validation
        if format_type == EmailFormat.HTML:
            if not any(tag in content.lower() for tag in ['<html', '<body', '<p>', '<div']):
                return False, "HTML format email must contain HTML tags"
        
        # Check for minimum content length
        if len(content) < 50:
            return False, "Email content is too short"
        
        # Check for maximum content length (reasonable limit)
        if len(content) > 10000:
            return False, "Email content exceeds maximum length"
        
        return True, None
    
    def extract_subject(self, content: str) -> Optional[str]:
        """Extract subject line from email content."""
        # Look for subject line pattern
        patterns = [
            r'Subject:\s*(.+?)(?:\n|$)',
            r'SUBJECT:\s*(.+?)(?:\n|$)',
            r'subject:\s*(.+?)(?:\n|$)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
