"""
Email Automation System - Main Entry Point

This is a comprehensive email automation system that generates professional emails
using Azure OpenAI with the following features:
- Structured content generation
- Formatting correctness and consistency
- Edge case handling (long inputs, special characters)
- Template validation and rendering

Author: Email Automation Team
Version: 1.0.0
"""

import os
import sys
from dotenv import load_dotenv
from typing import Optional

from config import AzureOpenAIConfig, set_config
from email_generator import EmailGenerator
from templates import EmailFormat


def print_banner():
    """Print application banner."""
    print("="*70)
    print(" "*20 + "EMAIL AUTOMATION SYSTEM")
    print("="*70)
    print("\nBuilding reliable email generation systems:")
    print("  ✓ Structured content generation")
    print("  ✓ Formatting correctness and consistency")
    print("  ✓ Edge case handling (long inputs, special characters)")
    print("  ✓ Template validation and rendering")
    print("="*70)
    print()


def print_menu():
    """Print main menu."""
    print("\n" + "="*70)
    print("MAIN MENU")
    print("="*70)
    print("1. Generate Welcome Email")
    print("2. Generate Follow-up Email")
    print("3. Generate Reminder Email")
    print("4. Generate Announcement Email")
    print("5. Generate Support Email")
    print("6. Generate Custom Email")
    print("7. List All Templates")
    print("8. Run Tests")
    print("9. Demo Mode (Generate All Types)")
    print("0. Exit")
    print("="*70)


def generate_welcome_email(generator: EmailGenerator):
    """Generate a welcome email."""
    print("\n--- WELCOME EMAIL GENERATOR ---")
    
    company_name = input("Company Name: ").strip()
    user_name = input("User Name: ").strip()
    product = input("Product/Service: ").strip()
    tone = input("Tone (optional, default: professional and friendly): ").strip()
    
    fields = {
        "company_name": company_name,
        "user_name": user_name,
        "product": product
    }
    
    if tone:
        fields["tone"] = tone
    
    print("\nGenerating email...")
    result = generator.generate_email("welcome", fields)
    
    display_result(result)


def generate_followup_email(generator: EmailGenerator):
    """Generate a follow-up email."""
    print("\n--- FOLLOW-UP EMAIL GENERATOR ---")
    
    context = input("Context: ").strip()
    recipient_name = input("Recipient Name: ").strip()
    purpose = input("Purpose: ").strip()
    previous_interaction = input("Previous Interaction (optional): ").strip()
    
    fields = {
        "context": context,
        "recipient_name": recipient_name,
        "purpose": purpose
    }
    
    if previous_interaction:
        fields["previous_interaction"] = previous_interaction
    
    print("\nGenerating email...")
    result = generator.generate_email("follow_up", fields)
    
    display_result(result)


def generate_reminder_email(generator: EmailGenerator):
    """Generate a reminder email."""
    print("\n--- REMINDER EMAIL GENERATOR ---")
    
    event = input("Event/Task: ").strip()
    datetime = input("Date/Time: ").strip()
    recipient_name = input("Recipient Name: ").strip()
    details = input("Additional Details (optional): ").strip()
    
    fields = {
        "event": event,
        "datetime": datetime,
        "recipient_name": recipient_name
    }
    
    if details:
        fields["details"] = details
    
    print("\nGenerating email...")
    result = generator.generate_email("reminder", fields)
    
    display_result(result)


def generate_announcement_email(generator: EmailGenerator):
    """Generate an announcement email."""
    print("\n--- ANNOUNCEMENT EMAIL GENERATOR ---")
    
    company_name = input("Company Name: ").strip()
    announcement = input("Announcement: ").strip()
    effective_date = input("Effective Date (optional): ").strip()
    impact = input("Impact (optional): ").strip()
    
    fields = {
        "company_name": company_name,
        "announcement": announcement
    }
    
    if effective_date:
        fields["effective_date"] = effective_date
    if impact:
        fields["impact"] = impact
    
    print("\nGenerating email...")
    result = generator.generate_email("announcement", fields)
    
    display_result(result)


def generate_support_email(generator: EmailGenerator):
    """Generate a support email."""
    print("\n--- SUPPORT EMAIL GENERATOR ---")
    
    customer_name = input("Customer Name: ").strip()
    issue = input("Issue: ").strip()
    solution = input("Solution: ").strip()
    ticket_number = input("Ticket Number (optional): ").strip()
    
    fields = {
        "customer_name": customer_name,
        "issue": issue,
        "solution": solution
    }
    
    if ticket_number:
        fields["ticket_number"] = ticket_number
    
    print("\nGenerating email...")
    result = generator.generate_email("support", fields)
    
    display_result(result)


def generate_custom_email(generator: EmailGenerator):
    """Generate a custom email."""
    print("\n--- CUSTOM EMAIL GENERATOR ---")
    
    purpose = input("Purpose: ").strip()
    context = input("Context: ").strip()
    tone = input("Tone (default: professional): ").strip() or "professional"
    
    print("\nFormat options: 1) Plain Text  2) HTML  3) Markdown")
    format_choice = input("Choose format (1-3, default: 1): ").strip() or "1"
    
    format_map = {
        "1": EmailFormat.PLAIN,
        "2": EmailFormat.HTML,
        "3": EmailFormat.MARKDOWN
    }
    format_type = format_map.get(format_choice, EmailFormat.PLAIN)
    
    print("\nGenerating email...")
    result = generator.generate_custom_email(
        purpose=purpose,
        context=context,
        format_type=format_type,
        tone=tone
    )
    
    display_result(result)


def list_templates(generator: EmailGenerator):
    """List all available templates."""
    print("\n--- AVAILABLE EMAIL TEMPLATES ---")
    
    templates = generator.list_available_templates()
    
    for i, template_name in enumerate(templates, 1):
        info = generator.get_template_info(template_name)
        if info:
            print(f"\n{i}. {template_name.upper()}")
            print(f"   Type: {info['type']}")
            print(f"   Format: {info['format']}")
            print(f"   Required fields: {', '.join(info['required_fields'])}")
            if info['optional_fields']:
                print(f"   Optional fields: {', '.join(info['optional_fields'])}")


def demo_mode(generator: EmailGenerator):
    """Run demo mode with sample data."""
    print("\n--- DEMO MODE: GENERATING SAMPLE EMAILS ---")
    
    demos = [
        {
            "name": "Welcome Email",
            "template": "welcome",
            "fields": {
                "company_name": "TechCorp",
                "user_name": "Alice Johnson",
                "product": "CloudSync Pro"
            }
        },
        {
            "name": "Follow-up Email",
            "template": "follow_up",
            "fields": {
                "context": "Product Demo",
                "recipient_name": "Bob Smith",
                "purpose": "Check if there are any questions",
                "previous_interaction": "Demo session on February 18, 2026"
            }
        },
        {
            "name": "Reminder Email",
            "template": "reminder",
            "fields": {
                "event": "Team Meeting",
                "datetime": "February 20, 2026 at 2:00 PM",
                "recipient_name": "Carol Williams",
                "details": "Quarterly review and planning session"
            }
        }
    ]
    
    for demo in demos:
        print(f"\n{'='*70}")
        print(f"Generating: {demo['name']}")
        print(f"{'='*70}")
        
        result = generator.generate_email(demo['template'], demo['fields'])
        display_result(result)
        
        input("\nPress Enter to continue to next demo...")


def display_result(result: dict):
    """Display generation result."""
    print("\n" + "="*70)
    if result["success"]:
        print("✓ EMAIL GENERATED SUCCESSFULLY")
        print("="*70)
        print(f"\nTemplate Used: {result.get('template_used', 'N/A')}")
        print(f"Format: {result.get('format', 'N/A')}")
        print(f"\nSubject: {result['subject']}")
        print("\n" + "-"*70)
        print("Body:")
        print("-"*70)
        print(result['body'])
        print("="*70)
    else:
        print("✗ EMAIL GENERATION FAILED")
        print("="*70)
        print(f"\nError: {result['error']}")
        print("="*70)


def run_tests():
    """Run the test suite."""
    print("\n--- RUNNING TESTS ---")
    print("This will run the comprehensive test suite...")
    print("Testing:")
    print("  - Structured content generation")
    print("  - Formatting correctness and consistency")
    print("  - Edge case handling (long inputs, special characters)")
    print("  - Template validation and rendering")
    print("\nStarting tests...\n")
    
    try:
        from tests import run_tests as execute_tests
        success = execute_tests(verbose=True)
        
        if success:
            print("\n✓ All tests passed!")
        else:
            print("\n✗ Some tests failed. Please check the output above.")
    except Exception as e:
        print(f"\n✗ Error running tests: {str(e)}")


def initialize_system() -> Optional[EmailGenerator]:
    """Initialize the email automation system."""
    try:
        # Load environment variables
        load_dotenv()
        
        # Check if required environment variables are set
        required_vars = [
            'AZURE_OPENAI_API_KEY',
            'AZURE_OPENAI_ENDPOINT',
            'AZURE_DEPLOYMENT_NAME'
        ]
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars:
            print("\n⚠ WARNING: Missing environment variables!")
            print(f"Missing: {', '.join(missing_vars)}")
            print("\nPlease set these variables in your .env file.")
            print("Example .env file has been created (.env.example)")
            return None
        
        # Create configuration
        config = AzureOpenAIConfig.from_env()
        set_config(config)
        
        # Create email generator
        generator = EmailGenerator(config)
        
        print("✓ System initialized successfully!")
        print(f"✓ Connected to: {config.endpoint}")
        print(f"✓ Using deployment: {config.deployment_name}")
        
        return generator
    
    except Exception as e:
        print(f"\n✗ Error initializing system: {str(e)}")
        return None


def main():
    """Main application entry point."""
    print_banner()
    
    # Initialize system
    generator = initialize_system()
    
    if not generator:
        print("\n✗ System initialization failed.")
        print("Please ensure your .env file is configured correctly.")
        input("\nPress Enter to exit...")
        return 1
    
    # Main application loop
    while True:
        print_menu()
        choice = input("\nEnter your choice (0-9): ").strip()
        
        try:
            if choice == "0":
                print("\nThank you for using Email Automation System!")
                print("Goodbye! 👋")
                break
            
            elif choice == "1":
                generate_welcome_email(generator)
            
            elif choice == "2":
                generate_followup_email(generator)
            
            elif choice == "3":
                generate_reminder_email(generator)
            
            elif choice == "4":
                generate_announcement_email(generator)
            
            elif choice == "5":
                generate_support_email(generator)
            
            elif choice == "6":
                generate_custom_email(generator)
            
            elif choice == "7":
                list_templates(generator)
            
            elif choice == "8":
                run_tests()
            
            elif choice == "9":
                demo_mode(generator)
            
            else:
                print("\n⚠ Invalid choice. Please select 0-9.")
        
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            continue
        
        except Exception as e:
            print(f"\n✗ An error occurred: {str(e)}")
            continue
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
