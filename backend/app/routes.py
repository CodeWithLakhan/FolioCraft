from flask import Blueprint, request, jsonify
import os
from werkzeug.utils import secure_filename
from .utils import parse_document
from .gemini import generate
import json
import re
import ast


main = Blueprint('main', __name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@main.route('/upload', methods=['POST', 'OPTIONS'])
def upload_file():
    if request.method == 'OPTIONS':
        return '', 200
        
    if 'resume' not in request.files:
        return jsonify({'error': 'No file found'}), 400
    
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
        
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    try:
        parsed_data = parse_document(filepath)
        
        try:
            enhanced_data = generate(parsed_data)

            txt_filepath = os.path.join(UPLOAD_FOLDER, 'xyz.js')
            with open(txt_filepath, 'w', encoding='utf-8') as f:
                f.write(str(enhanced_data))

            return jsonify({
                'enhanced_data': enhanced_data
            }), 200
        except Exception as gemini_error:
            return jsonify({
                'error': f'Gemini enhancement failed: {str(gemini_error)}'
            }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@main.route("/api/profile", methods=["GET", "POST"])
def handle_profile():
    if request.method == "GET":
        try:
            filepath = os.path.join(UPLOAD_FOLDER, 'xyz.js')
            if not os.path.exists(filepath):
                return jsonify({'error': 'Profile file not found'}), 404

            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                
            profile_match = re.search(r'const PROFILE = ({[\s\S]*?});', content)
            if not profile_match:
                return jsonify({'error': 'Invalid profile format'}), 400
                
            profile_str = profile_match.group(1)
            
            profile_str = re.sub(r'//.*?$', '', profile_str, flags=re.MULTILINE)
            profile_str = re.sub(r'/\*.*?\*/', '', profile_str, flags=re.DOTALL)
            
            profile_str = profile_str.replace('null', 'null')
            profile_str = profile_str.replace('true', 'true')
            profile_str = profile_str.replace('false', 'false')
            
            profile_str = re.sub(r',(\s*[}\]])', r'\1', profile_str)
            
            profile_str = re.sub(r'([{,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', profile_str)
            
            profile_str = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', profile_str)
            profile_str = re.sub(r'\s+', ' ', profile_str)
            
            try:
                try:
                    profile = json.loads(profile_str)
                except json.JSONDecodeError:
                    profile_str = re.sub(r'([{,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', profile_str)
                    
                    profile_str = re.sub(r'}\s*{', '},{', profile_str)
                    profile_str = re.sub(r']\s*{', '],[', profile_str)
                    profile_str = re.sub(r'}\s*\[', '},[', profile_str)
                    profile_str = re.sub(r']\s*\[', '],[', profile_str)
                    
                    profile_str = re.sub(r':\s*([a-zA-Z_][a-zA-Z0-9_]*)([,\s}])', r':"\1"\2', profile_str)
                    
                    profile = json.loads(profile_str)
                
                if 'links' in profile:
                    for platform, data in profile['links'].items():
                        if 'url' in data and data['url']:
                            url = data['url']
                            if url.startswith('https://'):
                                url = url[8:]
                            elif url.startswith('http://'):
                                url = url[7:]
                            if url.endswith('/'):
                                url = url[:-1]
                            data['url'] = url
                
                return jsonify(profile)
            except json.JSONDecodeError as e:
                print(f"Debug - Parse Error: {str(e)}")
                print(f"Debug - Profile string: {profile_str}")
                return jsonify({'error': f'Failed to parse profile data: {str(e)}'}), 400
                
        except Exception as e:
            print(f"Debug - General Error: {str(e)}")
            return jsonify({'error': f'Failed to read profile: {str(e)}'}), 500
    
    elif request.method == "POST":
        try:
            if request.json.get('format') == 'js':
                js_content = f"const PROFILE = {request.json['data']};\n"
            else:
                def convert_none_to_null(obj):
                    if obj is None:
                        return "null"
                    elif isinstance(obj, dict):
                        return {k: convert_none_to_null(v) for k, v in obj.items()}
                    elif isinstance(obj, list):
                        return [convert_none_to_null(item) for item in obj]
                    return obj
                
                js_profile = convert_none_to_null(request.json)
                
                js_content = "const PROFILE = " + json.dumps(js_profile, indent=2) + ";\n"
                js_content = re.sub(r'"([^"]+)":', r'\1:', js_content)
            
            filepath = os.path.join(UPLOAD_FOLDER, 'xyz.js')
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(js_content)
            
            return jsonify({'message': 'Profile updated successfully'}), 200
            
        except Exception as e:
            print(f"Debug - Save Error: {str(e)}")
            return jsonify({'error': f'Failed to save profile: {str(e)}'}), 500

@main.route('/api/templates', methods=['GET'])
def get_templates():
    try:
        templates_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'frontend', 'public', 'templates')
        templates_dir = os.path.abspath(templates_dir)
        templates = [name for name in os.listdir(templates_dir) if os.path.isdir(os.path.join(templates_dir, name))]
        return jsonify({'templates': templates})
    except Exception as e:
        return jsonify({'error': str(e)}), 500