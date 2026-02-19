"""
Flask API Backend for Email Automation System
Provides REST API endpoints for email generation
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os

from email_generator import EmailGenerator
from templates import EmailFormat
from config import AzureOpenAIConfig, set_config

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize email generator
try:
    config = AzureOpenAIConfig.from_env()
    set_config(config)
    generator = EmailGenerator(config)
    print("✓ Email generator initialized successfully!")
except Exception as e:
    print(f"✗ Error initializing email generator: {e}")
    generator = None


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Email Automation API',
        'version': '1.0.0',
        'generator_ready': generator is not None
    })


@app.route('/api/templates', methods=['GET'])
def get_templates():
    """Get all available email templates"""
    if not generator:
        return jsonify({'error': 'Email generator not initialized'}), 500
    
    try:
        template_names = generator.list_available_templates()
        templates_info = []
        
        for name in template_names:
            info = generator.get_template_info(name)
            if info:
                templates_info.append(info)
        
        return jsonify({
            'success': True,
            'templates': templates_info
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/templates/<template_name>', methods=['GET'])
def get_template_info(template_name):
    """Get information about a specific template"""
    if not generator:
        return jsonify({'error': 'Email generator not initialized'}), 500
    
    try:
        info = generator.get_template_info(template_name)
        
        if info:
            return jsonify({
                'success': True,
                'template': info
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Template "{template_name}" not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/generate', methods=['POST'])
def generate_email():
    """Generate an email using a template"""
    if not generator:
        return jsonify({'error': 'Email generator not initialized'}), 500
    
    try:
        data = request.json
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        template_name = data.get('template_name')
        fields = data.get('fields', {})
        format_type = data.get('format')
        additional_instructions = data.get('additional_instructions')
        
        if not template_name:
            return jsonify({
                'success': False,
                'error': 'template_name is required'
            }), 400
        
        # Convert format string to EmailFormat enum if provided
        email_format = None
        if format_type:
            format_map = {
                'plain': EmailFormat.PLAIN,
                'html': EmailFormat.HTML,
                'markdown': EmailFormat.MARKDOWN
            }
            email_format = format_map.get(format_type.lower())
        
        # Generate email
        result = generator.generate_email(
            template_name=template_name,
            fields=fields,
            format_type=email_format,
            additional_instructions=additional_instructions
        )
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/generate/custom', methods=['POST'])
def generate_custom_email():
    """Generate a custom email without using a template"""
    if not generator:
        return jsonify({'error': 'Email generator not initialized'}), 500
    
    try:
        data = request.json
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        purpose = data.get('purpose')
        context = data.get('context')
        tone = data.get('tone', 'professional')
        format_type = data.get('format', 'plain')
        max_length = data.get('max_length', 500)
        
        if not purpose or not context:
            return jsonify({
                'success': False,
                'error': 'purpose and context are required'
            }), 400
        
        # Convert format string to EmailFormat enum
        format_map = {
            'plain': EmailFormat.PLAIN,
            'html': EmailFormat.HTML,
            'markdown': EmailFormat.MARKDOWN
        }
        email_format = format_map.get(format_type.lower(), EmailFormat.PLAIN)
        
        # Generate custom email
        result = generator.generate_custom_email(
            purpose=purpose,
            context=context,
            format_type=email_format,
            tone=tone,
            max_length=max_length
        )
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get API configuration information"""
    return jsonify({
        'deployment': os.getenv('AZURE_DEPLOYMENT_NAME'),
        'endpoint': os.getenv('AZURE_OPENAI_ENDPOINT'),
        'api_configured': all([
            os.getenv('AZURE_OPENAI_API_KEY'),
            os.getenv('AZURE_OPENAI_ENDPOINT'),
            os.getenv('AZURE_DEPLOYMENT_NAME')
        ])
    })


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    print("="*70)
    print(" "*20 + "EMAIL AUTOMATION API")
    print("="*70)
    print("\nStarting Flask server...")
    print("API will be available at: http://localhost:5000")
    print("\nAvailable endpoints:")
    print("  GET  /api/health              - Health check")
    print("  GET  /api/templates           - List all templates")
    print("  GET  /api/templates/<name>    - Get template info")
    print("  POST /api/generate            - Generate email from template")
    print("  POST /api/generate/custom     - Generate custom email")
    print("  GET  /api/config              - Get configuration")
    print("="*70)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
