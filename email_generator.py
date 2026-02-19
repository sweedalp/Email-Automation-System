"""
Email Generator module using Azure OpenAI.
Handles email generation with structured content, formatting, and edge case handling.
"""

import re
import html
from typing import Optional, Dict, Any
from openai import AzureOpenAI
from config import AzureOpenAIConfig, get_config
from templates import EmailTemplate, TemplateManager, EmailFormat


class EmailGenerator:
    """Generates emails using Azure OpenAI."""
    
    def __init__(self, config: Optional[AzureOpenAIConfig] = None):
        """Initialize the email generator with Azure OpenAI configuration."""
        self.config = config or get_config()
        self.client = AzureOpenAI(
            api_key=self.config.api_key,
            api_version=self.config.api_version,
            azure_endpoint=self.config.endpoint
        )
        self.template_manager = TemplateManager()
    
    def generate_email(
        self,
        template_name: str,
        fields: Dict[str, str],
        format_type: Optional[EmailFormat] = None,
        additional_instructions: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate an email using a template.
        
        Args:
            template_name: Name of the template to use
            fields: Dictionary of field values for the template
            format_type: Override template's default format
            additional_instructions: Additional instructions for generation
        
        Returns:
            Dictionary containing:
                - success: bool
                - subject: str (if successful)
                - body: str (if successful)
                - format: str (if successful)
                - error: str (if failed)
        """
        try:
            # Get template
            template = self.template_manager.get_template(template_name)
            if not template:
                return {
                    "success": False,
                    "error": f"Template '{template_name}' not found"
                }
            
            # Validate fields
            is_valid, error_msg = template.validate_fields(fields)
            if not is_valid:
                return {
                    "success": False,
                    "error": error_msg
                }
            
            # Handle edge cases in inputs
            fields = self._sanitize_fields(fields)
            
            # Set default tone if not provided
            if "tone" not in fields:
                fields["tone"] = "professional and friendly"
            
            # Render prompt
            prompt = template.render_prompt(**fields)
            
            # Add additional instructions if provided
            if additional_instructions:
                prompt += f"\n\nAdditional instructions: {additional_instructions}"
            
            # Override format if specified
            output_format = format_type or template.format
            
            # Generate email using Azure OpenAI
            email_content = self._call_openai(prompt)
            
            # Validate generated content
            is_valid, error_msg = self.template_manager.validate_content(
                email_content,
                output_format
            )
            if not is_valid:
                return {
                    "success": False,
                    "error": f"Generated content validation failed: {error_msg}"
                }
            
            # Extract subject and body
            subject = self.template_manager.extract_subject(email_content)
            body = self._extract_body(email_content, subject)
            
            # Apply formatting
            formatted_body = self._apply_formatting(body, output_format)
            
            return {
                "success": True,
                "subject": subject or "No Subject",
                "body": formatted_body,
                "format": output_format.value,
                "template_used": template_name
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Email generation failed: {str(e)}"
            }
    
    def generate_custom_email(
        self,
        purpose: str,
        context: str,
        format_type: EmailFormat = EmailFormat.PLAIN,
        tone: str = "professional",
        max_length: int = 500
    ) -> Dict[str, Any]:
        """
        Generate a custom email without using a template.
        
        Args:
            purpose: Purpose of the email
            context: Context and details for the email
            format_type: Format of the email (plain, html, markdown)
            tone: Tone of the email
            max_length: Maximum length of the email body in words
        
        Returns:
            Dictionary containing generation results
        """
        try:
            # Sanitize inputs
            purpose = self._sanitize_text(purpose)
            context = self._sanitize_text(context)
            
            # Build prompt
            prompt = f"""Generate a professional email with the following requirements:

Purpose: {purpose}
Context: {context}
Tone: {tone}
Format: {format_type.value}
Maximum length: {max_length} words

The email should:
- Include a clear and concise subject line (prefixed with "Subject: ")
- Be well-structured and formatted
- Match the specified tone
- Be approximately {max_length} words or less
- Be appropriate for {format_type.value} format"""

            # Generate email
            email_content = self._call_openai(prompt)
            
            # Extract components
            subject = self.template_manager.extract_subject(email_content)
            body = self._extract_body(email_content, subject)
            formatted_body = self._apply_formatting(body, format_type)
            
            return {
                "success": True,
                "subject": subject or "No Subject",
                "body": formatted_body,
                "format": format_type.value,
                "template_used": "custom"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Custom email generation failed: {str(e)}"
            }
    
    def _call_openai(self, prompt: str) -> str:
        """Call Azure OpenAI API to generate content."""
        try:
            response = self.client.chat.completions.create(
                model=self.config.deployment_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional email writer. Generate clear, "
                                 "well-formatted, and appropriate emails based on the given requirements."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            raise Exception(f"OpenAI API call failed: {str(e)}")
    
    def _sanitize_fields(self, fields: Dict[str, str]) -> Dict[str, str]:
        """Sanitize input fields to handle edge cases."""
        sanitized = {}
        for key, value in fields.items():
            if isinstance(value, str):
                sanitized[key] = self._sanitize_text(value)
            else:
                sanitized[key] = str(value)
        return sanitized
    
    def _sanitize_text(self, text: str) -> str:
        """
        Sanitize text input to handle special characters and edge cases.
        - Handles extra long inputs
        - Handles special characters
        - Removes potentially harmful content
        """
        if not text:
            return ""
        
        # Limit extremely long inputs (keep first 5000 chars)
        if len(text) > 5000:
            text = text[:5000] + "..."
        
        # Remove control characters except newlines and tabs
        text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
    
    def _extract_body(self, content: str, subject: Optional[str]) -> str:
        """Extract body from email content, removing subject line."""
        if not subject:
            return content
        
        # Remove subject line from content
        body = re.sub(
            r'Subject:\s*' + re.escape(subject) + r'\s*\n?',
            '',
            content,
            flags=re.IGNORECASE
        )
        
        return body.strip()
    
    def _apply_formatting(self, body: str, format_type: EmailFormat) -> str:
        """Apply format-specific formatting to email body."""
        if format_type == EmailFormat.HTML:
            # Ensure proper HTML structure if not already present
            if not body.strip().startswith('<'):
                # Convert plain text to HTML
                body = html.escape(body)
                body = body.replace('\n\n', '</p><p>')
                body = body.replace('\n', '<br>')
                body = f'<html><body><p>{body}</p></body></html>'
        
        elif format_type == EmailFormat.MARKDOWN:
            # Ensure proper markdown formatting
            if not any(marker in body for marker in ['#', '**', '*', '-', '>']):
                # Add basic markdown structure if missing
                lines = body.split('\n\n')
                if len(lines) > 1:
                    body = '\n\n'.join(lines)
        
        return body
    
    def list_available_templates(self) -> list:
        """List all available email templates."""
        return self.template_manager.list_templates()
    
    def get_template_info(self, template_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific template."""
        template = self.template_manager.get_template(template_name)
        if not template:
            return None
        
        return {
            "name": template.name,
            "type": template.email_type.value,
            "format": template.format.value,
            "required_fields": template.required_fields,
            "optional_fields": template.optional_fields
        }
