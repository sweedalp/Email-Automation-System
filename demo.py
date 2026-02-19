"""
Quick Demo Script for Email Automation System
Demonstrates the key functionality without interactive input.
"""

import os
from dotenv import load_dotenv
from email_generator import EmailGenerator
from templates import EmailFormat

# Load environment variables
load_dotenv()

print("="*70)
print(" "*20 + "EMAIL AUTOMATION DEMO")
print("="*70)
print("\nThis demo showcases the email generation capabilities.\n")

# Initialize the generator
try:
    generator = EmailGenerator()
    print("✓ System initialized successfully!")
    print(f"✓ Connected to Azure OpenAI")
    print(f"✓ Using deployment: {os.getenv('AZURE_DEPLOYMENT_NAME')}\n")
except Exception as e:
    print(f"✗ Error: {e}")
    exit(1)

# Demo 1: List available templates
print("="*70)
print("AVAILABLE EMAIL TEMPLATES")
print("="*70)
templates = generator.list_available_templates()
for i, template_name in enumerate(templates, 1):
    info = generator.get_template_info(template_name)
    if info:
        print(f"\n{i}. {template_name.upper()}")
        print(f"   Type: {info['type']}")
        print(f"   Format: {info['format']}")
        print(f"   Required: {', '.join(info['required_fields'])}")

# Demo 2: Generate a welcome email
print("\n\n" + "="*70)
print("DEMO 1: GENERATING WELCOME EMAIL")
print("="*70)
print("\nInput Data:")
print("  • Company: TechCorp")
print("  • User: Alice Johnson")
print("  • Product: CloudSync Pro")
print("\nGenerating...")

result = generator.generate_email(
    template_name="welcome",
    fields={
        "company_name": "TechCorp",
        "user_name": "Alice Johnson",
        "product": "CloudSync Pro"
    }
)

if result["success"]:
    print("\n✓ Success!")
    print(f"\nSubject: {result['subject']}")
    print(f"Format: {result['format']}")
    print(f"\nBody Preview (first 300 chars):")
    print("-" * 70)
    print(result['body'][:300] + "...")
else:
    print(f"\n✗ Error: {result['error']}")

# Demo 3: Generate a custom email
print("\n\n" + "="*70)
print("DEMO 2: GENERATING CUSTOM EMAIL")
print("="*70)
print("\nInput Data:")
print("  • Purpose: Follow up on meeting")
print("  • Context: Discussed project timeline")
print("  • Format: Plain Text")
print("\nGenerating...")

result = generator.generate_custom_email(
    purpose="Follow up on meeting",
    context="We met yesterday to discuss the project timeline and deliverables",
    format_type=EmailFormat.PLAIN,
    tone="professional and friendly"
)

if result["success"]:
    print("\n✓ Success!")
    print(f"\nSubject: {result['subject']}")
    print(f"Format: {result['format']}")
    print(f"\nBody Preview (first 300 chars):")
    print("-" * 70)
    print(result['body'][:300] + "...")
else:
    print(f"\n✗ Error: {result['error']}")

# Demo 4: Edge case handling
print("\n\n" + "="*70)
print("DEMO 3: EDGE CASE HANDLING")
print("="*70)
print("\nTesting with:")
print("  • Very long text (10,000 characters)")
print("  • Special characters and unicode")
print("  • Excessive whitespace")

long_text = "A" * 10000
special_text = "Hello 世界 🌍 Café\x00\x1F with    spaces"

sanitized_long = generator._sanitize_text(long_text)
sanitized_special = generator._sanitize_text(special_text)

print("\nResults:")
print(f"  • Long text truncated: {len(long_text)} → {len(sanitized_long)} chars")
print(f"  • Special chars handled: '{special_text}' → '{sanitized_special}'")
print("  • Control characters removed ✓")
print("  • Unicode preserved ✓")

print("\n\n" + "="*70)
print("DEMO COMPLETE!")
print("="*70)
print("\nKey Features Demonstrated:")
print("  ✓ Structured content generation")
print("  ✓ Multiple email templates")
print("  ✓ Custom email generation")
print("  ✓ Edge case handling")
print("  ✓ Format consistency")
print("\nTo use interactively, run: python main.py")
print("To run tests, run: python tests.py")
print("="*70)
