"""
Comprehensive test suite for Email Automation system.
Tests structured content generation, formatting correctness,
edge case handling, and template validation.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import AzureOpenAIConfig, EmailConfig
from templates import (
    EmailTemplate, EmailType, EmailFormat, TemplateManager
)
from email_generator import EmailGenerator


class TestStructuredContentGeneration(unittest.TestCase):
    """Test structured content generation."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = AzureOpenAIConfig(
            api_key="test_key",
            endpoint="https://test.openai.azure.com/",
            deployment_name="test-deployment"
        )
    
    def test_template_creation(self):
        """Test creating email templates."""
        template = EmailTemplate(
            name="test_template",
            email_type=EmailType.WELCOME,
            format=EmailFormat.PLAIN,
            prompt_template="Hello {name}!",
            required_fields=["name"]
        )
        
        self.assertEqual(template.name, "test_template")
        self.assertEqual(template.email_type, EmailType.WELCOME)
        self.assertEqual(len(template.required_fields), 1)
    
    def test_template_field_validation(self):
        """Test template field validation."""
        template = EmailTemplate(
            name="test",
            email_type=EmailType.WELCOME,
            format=EmailFormat.PLAIN,
            prompt_template="Hello {name} from {company}!",
            required_fields=["name", "company"]
        )
        
        # Valid fields
        is_valid, error = template.validate_fields({"name": "John", "company": "Acme"})
        self.assertTrue(is_valid)
        self.assertIsNone(error)
        
        # Missing required field
        is_valid, error = template.validate_fields({"name": "John"})
        self.assertFalse(is_valid)
        self.assertIn("company", error)
    
    def test_template_prompt_rendering(self):
        """Test template prompt rendering."""
        template = EmailTemplate(
            name="test",
            email_type=EmailType.WELCOME,
            format=EmailFormat.PLAIN,
            prompt_template="Hello {name} from {company}!",
            required_fields=["name", "company"]
        )
        
        rendered = template.render_prompt(name="John", company="Acme Corp")
        self.assertIn("John", rendered)
        self.assertIn("Acme Corp", rendered)
    
    def test_default_templates_loaded(self):
        """Test that default templates are loaded."""
        manager = TemplateManager()
        templates = manager.list_templates()
        
        self.assertGreater(len(templates), 0)
        self.assertIn("welcome", templates)
        self.assertIn("follow_up", templates)
        self.assertIn("reminder", templates)


class TestFormattingCorrectnessAndConsistency(unittest.TestCase):
    """Test formatting correctness and consistency."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = TemplateManager()
    
    def test_plain_text_format_validation(self):
        """Test plain text format validation."""
        content = "Subject: Test Email\n\nThis is a plain text email body."
        is_valid, error = self.manager.validate_content(content, EmailFormat.PLAIN)
        self.assertTrue(is_valid)
    
    def test_html_format_validation(self):
        """Test HTML format validation."""
        content = """Subject: Test Email
        
<html>
<body>
<p>This is an HTML email body.</p>
</body>
</html>"""
        is_valid, error = self.manager.validate_content(content, EmailFormat.HTML)
        self.assertTrue(is_valid)
    
    def test_html_format_missing_tags(self):
        """Test HTML format validation fails without HTML tags."""
        content = "Subject: Test Email\n\nThis is just plain text."
        is_valid, error = self.manager.validate_content(content, EmailFormat.HTML)
        self.assertFalse(is_valid)
        self.assertIn("HTML", error)
    
    def test_empty_content_validation(self):
        """Test empty content validation fails."""
        is_valid, error = self.manager.validate_content("", EmailFormat.PLAIN)
        self.assertFalse(is_valid)
        self.assertIn("empty", error.lower())
    
    def test_missing_subject_validation(self):
        """Test content without subject line fails validation."""
        content = "This is just a body without a subject line."
        is_valid, error = self.manager.validate_content(content, EmailFormat.PLAIN)
        self.assertFalse(is_valid)
        self.assertIn("subject", error.lower())
    
    def test_subject_extraction(self):
        """Test subject line extraction."""
        test_cases = [
            ("Subject: Test Email\n\nBody content", "Test Email"),
            ("SUBJECT: Another Test\n\nBody", "Another Test"),
            ("subject: lowercase test\n\nBody", "lowercase test"),
        ]
        
        for content, expected_subject in test_cases:
            subject = self.manager.extract_subject(content)
            self.assertEqual(subject, expected_subject)
    
    def test_content_length_validation(self):
        """Test content length validation."""
        # Too short
        short_content = "Subject: Hi\n\nHi"
        is_valid, error = self.manager.validate_content(short_content, EmailFormat.PLAIN)
        self.assertFalse(is_valid)
        self.assertIn("short", error.lower())
        
        # Too long
        long_content = "Subject: Test\n\n" + "A" * 15000
        is_valid, error = self.manager.validate_content(long_content, EmailFormat.PLAIN)
        self.assertFalse(is_valid)
        self.assertIn("maximum", error.lower())


class TestEdgeCaseHandling(unittest.TestCase):
    """Test edge case handling (long inputs, special characters)."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = AzureOpenAIConfig(
            api_key="test_key",
            endpoint="https://test.openai.azure.com/",
            deployment_name="test-deployment"
        )
        self.generator = EmailGenerator(self.config)
    
    def test_sanitize_long_input(self):
        """Test handling of extremely long inputs."""
        long_text = "A" * 10000  # 10,000 characters
        sanitized = self.generator._sanitize_text(long_text)
        
        # Should be truncated to 5000 + "..."
        self.assertLessEqual(len(sanitized), 5003)
        self.assertTrue(sanitized.endswith("..."))
    
    def test_sanitize_special_characters(self):
        """Test handling of special characters."""
        text_with_special = "Hello\x00World\x1F!"
        sanitized = self.generator._sanitize_text(text_with_special)
        
        # Control characters should be removed
        self.assertNotIn("\x00", sanitized)
        self.assertNotIn("\x1F", sanitized)
        self.assertIn("Hello", sanitized)
        self.assertIn("World", sanitized)
    
    def test_sanitize_excessive_whitespace(self):
        """Test handling of excessive whitespace."""
        text_with_whitespace = "Hello     World\n\n\n\nTest"
        sanitized = self.generator._sanitize_text(text_with_whitespace)
        
        # Multiple spaces should be normalized
        self.assertNotIn("     ", sanitized)
        self.assertEqual(sanitized.count("  "), 0)
    
    def test_sanitize_empty_input(self):
        """Test handling of empty input."""
        sanitized = self.generator._sanitize_text("")
        self.assertEqual(sanitized, "")
        
        sanitized = self.generator._sanitize_text(None)
        self.assertEqual(sanitized, "")
    
    def test_sanitize_unicode_characters(self):
        """Test handling of unicode characters."""
        text_with_unicode = "Hello 世界 🌍 Café"
        sanitized = self.generator._sanitize_text(text_with_unicode)
        
        # Unicode should be preserved
        self.assertIn("世界", sanitized)
        self.assertIn("🌍", sanitized)
        self.assertIn("Café", sanitized)
    
    def test_sanitize_fields_dict(self):
        """Test sanitization of field dictionary."""
        fields = {
            "name": "John   Doe",
            "company": "A" * 6000,
            "email": "test@example.com"
        }
        
        sanitized = self.generator._sanitize_fields(fields)
        
        # Whitespace normalized
        self.assertNotIn("   ", sanitized["name"])
        
        # Long text truncated
        self.assertLess(len(sanitized["company"]), 6000)
        
        # Normal text preserved
        self.assertEqual(sanitized["email"], "test@example.com")
    
    def test_invalid_template_name(self):
        """Test handling of invalid template name."""
        result = self.generator.generate_email(
            template_name="nonexistent_template",
            fields={"name": "John"}
        )
        
        self.assertFalse(result["success"])
        self.assertIn("not found", result["error"])
    
    def test_missing_required_fields(self):
        """Test handling of missing required fields."""
        result = self.generator.generate_email(
            template_name="welcome",
            fields={"user_name": "John"}  # Missing company_name and product
        )
        
        self.assertFalse(result["success"])
        self.assertIn("Missing", result["error"])


class TestTemplateValidationAndRendering(unittest.TestCase):
    """Test template validation and rendering."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = TemplateManager()
    
    def test_get_existing_template(self):
        """Test retrieving existing template."""
        template = self.manager.get_template("welcome")
        self.assertIsNotNone(template)
        self.assertEqual(template.name, "welcome")
    
    def test_get_nonexistent_template(self):
        """Test retrieving nonexistent template."""
        template = self.manager.get_template("nonexistent")
        self.assertIsNone(template)
    
    def test_add_custom_template(self):
        """Test adding custom template."""
        custom_template = EmailTemplate(
            name="custom_test",
            email_type=EmailType.CUSTOM,
            format=EmailFormat.MARKDOWN,
            prompt_template="Custom: {field1}",
            required_fields=["field1"]
        )
        
        self.manager.add_template(custom_template)
        retrieved = self.manager.get_template("custom_test")
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "custom_test")
    
    def test_list_all_templates(self):
        """Test listing all templates."""
        templates = self.manager.list_templates()
        
        self.assertIsInstance(templates, list)
        self.assertGreater(len(templates), 0)
    
    def test_template_format_consistency(self):
        """Test that templates have consistent format."""
        for template_name in self.manager.list_templates():
            template = self.manager.get_template(template_name)
            
            # Should have all required attributes
            self.assertIsNotNone(template.name)
            self.assertIsNotNone(template.email_type)
            self.assertIsNotNone(template.format)
            self.assertIsNotNone(template.prompt_template)
            self.assertIsNotNone(template.required_fields)


class TestEmailGeneratorIntegration(unittest.TestCase):
    """Integration tests for email generator with mocked OpenAI."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = AzureOpenAIConfig(
            api_key="test_key",
            endpoint="https://test.openai.azure.com/",
            deployment_name="test-deployment"
        )
    
    @patch('email_generator.AzureOpenAI')
    def test_generate_welcome_email_success(self, mock_openai):
        """Test successful welcome email generation."""
        # Mock OpenAI response
        mock_response = MagicMock()
        mock_response.choices[0].message.content = """Subject: Welcome to Our Platform!

Dear John,

Welcome to Acme Corp! We're excited to have you on board.

Our product will help you achieve great things.

Best regards,
The Acme Team"""
        
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        generator = EmailGenerator(self.config)
        result = generator.generate_email(
            template_name="welcome",
            fields={
                "company_name": "Acme Corp",
                "user_name": "John",
                "product": "Our Platform"
            }
        )
        
        self.assertTrue(result["success"])
        self.assertIn("subject", result)
        self.assertIn("body", result)
        self.assertIn("Welcome", result["subject"])
    
    @patch('email_generator.AzureOpenAI')
    def test_generate_custom_email(self, mock_openai):
        """Test custom email generation."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = """Subject: Meeting Follow-up

Hi there,

This is a custom email generated for the meeting follow-up.

Best regards"""
        
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        generator = EmailGenerator(self.config)
        result = generator.generate_custom_email(
            purpose="Follow up on meeting",
            context="Met yesterday to discuss project",
            format_type=EmailFormat.PLAIN
        )
        
        self.assertTrue(result["success"])
        self.assertIn("subject", result)
        self.assertIn("body", result)
    
    def test_list_available_templates(self):
        """Test listing available templates."""
        generator = EmailGenerator(self.config)
        templates = generator.list_available_templates()
        
        self.assertIsInstance(templates, list)
        self.assertGreater(len(templates), 0)
    
    def test_get_template_info(self):
        """Test getting template information."""
        generator = EmailGenerator(self.config)
        info = generator.get_template_info("welcome")
        
        self.assertIsNotNone(info)
        self.assertEqual(info["name"], "welcome")
        self.assertIn("required_fields", info)
        self.assertIn("optional_fields", info)


class TestEmailConfig(unittest.TestCase):
    """Test email configuration."""
    
    def test_email_config_defaults(self):
        """Test email configuration default values."""
        config = EmailConfig()
        
        self.assertEqual(config.max_subject_length, 100)
        self.assertEqual(config.max_body_length, 5000)
        self.assertIn('plain', config.allowed_formats)
        self.assertIn('html', config.allowed_formats)
    
    def test_email_config_custom_values(self):
        """Test email configuration with custom values."""
        config = EmailConfig(
            max_subject_length=150,
            max_body_length=10000,
            allowed_formats=['plain']
        )
        
        self.assertEqual(config.max_subject_length, 150)
        self.assertEqual(config.max_body_length, 10000)
        self.assertEqual(len(config.allowed_formats), 1)


def run_tests(verbose=True):
    """Run all tests."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestStructuredContentGeneration))
    suite.addTests(loader.loadTestsFromTestCase(TestFormattingCorrectnessAndConsistency))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCaseHandling))
    suite.addTests(loader.loadTestsFromTestCase(TestTemplateValidationAndRendering))
    suite.addTests(loader.loadTestsFromTestCase(TestEmailGeneratorIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestEmailConfig))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests(verbose=True)
    sys.exit(0 if success else 1)
