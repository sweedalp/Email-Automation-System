# Email Automation System

A comprehensive email automation system that generates professional emails using Azure OpenAI, with a focus on reliability, consistency, and edge case handling.

## 🎯 Features

### Building Reliable Email Generation Systems

1. **✓ Structured Content Generation**
   - Pre-built templates for common email types
   - Custom email generation
   - Field validation and template rendering

2. **✓ Formatting Correctness and Consistency**
   - Support for Plain Text, HTML, and Markdown formats
   - Content validation and verification
   - Consistent structure across all generated emails

3. **✓ Edge Case Handling**
   - Long input truncation and handling
   - Special character sanitization
   - Unicode support
   - Excessive whitespace normalization

4. **✓ Template Validation and Rendering**
   - Required field validation
   - Template prompt rendering
   - Subject line extraction
   - Content length validation

## 📋 Prerequisites

- Python 3.8 or higher
- Azure OpenAI API access
- Azure OpenAI API key, endpoint, and deployment name

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd Email_Automation

# Install required packages
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the project root with your Azure OpenAI credentials:

```env
AZURE_OPENAI_API_KEY=your_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_DEPLOYMENT_NAME=gpt-4.1
```

A `.env.example` file is provided as a template.

### 3. Run the Application

```bash
python main.py
```

## 📚 Project Structure

```
Email_Automation/
│
├── main.py                 # Main entry point with interactive menu
├── config.py              # Configuration management
├── email_generator.py     # Core email generation logic
├── templates.py           # Email template system
├── tests.py              # Comprehensive test suite
│
├── .env                  # Your credentials (DO NOT commit)
├── .env.example         # Example configuration file
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🎮 Usage

### Interactive Mode

Run the main application:

```bash
python main.py
```

The interactive menu provides options to:
1. Generate Welcome Email
2. Generate Follow-up Email
3. Generate Reminder Email
4. Generate Announcement Email
5. Generate Support Email
6. Generate Custom Email
7. List All Templates
8. Run Tests
9. Demo Mode (Generate All Types)
0. Exit

### Programmatic Usage

```python
from email_generator import EmailGenerator
from templates import EmailFormat
from config import AzureOpenAIConfig

# Initialize with configuration
config = AzureOpenAIConfig.from_env()
generator = EmailGenerator(config)

# Generate a welcome email
result = generator.generate_email(
    template_name="welcome",
    fields={
        "company_name": "TechCorp",
        "user_name": "John Doe",
        "product": "CloudSync Pro"
    }
)

if result["success"]:
    print(f"Subject: {result['subject']}")
    print(f"Body: {result['body']}")
else:
    print(f"Error: {result['error']}")

# Generate a custom email
result = generator.generate_custom_email(
    purpose="Follow up on meeting",
    context="We met yesterday to discuss the new project",
    format_type=EmailFormat.PLAIN,
    tone="friendly and professional"
)
```

## 📝 Available Templates

### 1. Welcome Email
- **Type**: Welcome
- **Format**: HTML
- **Required Fields**: company_name, user_name, product
- **Optional Fields**: tone, additional_info

### 2. Follow-up Email
- **Type**: Follow-up
- **Format**: Plain Text
- **Required Fields**: context, recipient_name, purpose
- **Optional Fields**: previous_interaction, deadline

### 3. Reminder Email
- **Type**: Reminder
- **Format**: Plain Text
- **Required Fields**: event, datetime, recipient_name
- **Optional Fields**: details, location

### 4. Announcement Email
- **Type**: Announcement
- **Format**: HTML
- **Required Fields**: company_name, announcement
- **Optional Fields**: effective_date, impact, contact_info

### 5. Support Email
- **Type**: Support
- **Format**: Plain Text
- **Required Fields**: customer_name, issue, solution
- **Optional Fields**: ticket_number, additional_resources

## 🧪 Running Tests

The project includes comprehensive tests covering:
- Structured content generation
- Formatting correctness and consistency
- Edge case handling
- Template validation and rendering

Run tests from the interactive menu (option 8) or directly:

```bash
python tests.py
```

Or use unittest:

```bash
python -m unittest tests.py -v
```

### Test Categories

1. **TestStructuredContentGeneration**: Template creation, validation, and rendering
2. **TestFormattingCorrectnessAndConsistency**: Format validation and subject extraction
3. **TestEdgeCaseHandling**: Long inputs, special characters, sanitization
4. **TestTemplateValidationAndRendering**: Template management and consistency
5. **TestEmailGeneratorIntegration**: End-to-end email generation (with mocked API)
6. **TestEmailConfig**: Configuration validation

## 🔧 Configuration Options

### Azure OpenAI Configuration

```python
from config import AzureOpenAIConfig

config = AzureOpenAIConfig(
    api_key="your_key",
    endpoint="your_endpoint",
    deployment_name="your_deployment",
    api_version="2024-02-15-preview",  # Optional
    max_tokens=1000,                     # Optional
    temperature=0.7                      # Optional
)
```

### Email Configuration

```python
from config import EmailConfig

email_config = EmailConfig(
    max_subject_length=100,
    max_body_length=5000,
    allowed_formats=['plain', 'html', 'markdown']
)
```

## 🛡️ Security Best Practices

1. **Never commit your `.env` file** - It contains sensitive credentials
2. **Use environment variables** - Keep credentials separate from code
3. **Review generated content** - Always review AI-generated emails before sending
4. **Input validation** - All inputs are sanitized to prevent injection attacks
5. **API key rotation** - Regularly rotate your Azure OpenAI API keys

## 🔍 Edge Case Handling

The system automatically handles:

1. **Long Inputs**: Truncates to 5000 characters with "..." indicator
2. **Special Characters**: Removes control characters while preserving unicode
3. **Excessive Whitespace**: Normalizes multiple spaces and newlines
4. **Empty Inputs**: Returns appropriate empty string
5. **Unicode Characters**: Preserves international characters and emojis
6. **HTML Escaping**: Properly escapes HTML in plain text conversion

## 📊 Example Output

```
===============================================================================
✓ EMAIL GENERATED SUCCESSFULLY
===============================================================================

Template Used: welcome
Format: html

Subject: Welcome to TechCorp!

------------------------------------------------------------------------------
Body:
------------------------------------------------------------------------------
<html>
<body>
<p>Dear John Doe,</p>

<p>Welcome to TechCorp! We're thrilled to have you join our community.</p>

<p>Our CloudSync Pro platform will help you streamline your workflow and 
collaborate more effectively with your team.</p>

<p>To get started, simply log in to your account and explore the features.</p>

<p>If you have any questions, our support team is here to help!</p>

<p>Best regards,<br>
The TechCorp Team</p>
</body>
</html>
===============================================================================
```

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional email templates
- More format options
- Enhanced validation rules
- Additional test coverage
- Internationalization support

## 📄 License

This project is provided as-is for educational and commercial purposes.

## 🆘 Troubleshooting

### Common Issues

**Issue**: "Missing required environment variables"
- **Solution**: Ensure your `.env` file exists and contains all required variables

**Issue**: "OpenAI API call failed"
- **Solution**: Check your API key, endpoint, and deployment name are correct

**Issue**: "Template not found"
- **Solution**: Use `list_templates()` to see available templates

**Issue**: "Generated content validation failed"
- **Solution**: Check that your template generates proper content with subject line

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the test cases for usage examples
3. Check Azure OpenAI documentation
4. Review the code comments and docstrings

## 🎓 Learning Resources

- [Azure OpenAI Documentation](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)
- [Python dotenv](https://pypi.org/project/python-dotenv/)

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Author**: Email Automation Team
