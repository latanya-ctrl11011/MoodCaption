import tempfile
from flask import Flask, render_template, request, jsonify
import base64
import os
from io import BytesIO
from PIL import Image
import sys

# Import your caption generator
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from caption_generator import  generate_caption

app = Flask(__name__)

# @app.route('/test')
# def test():
#     return "<h1>Hello World!</h1>"

# @app.route('/check')
# def check_template():
#     return """
#     <!DOCTYPE html>
#     <html>
#     <head>
#         <title>Test Page</title>
#     </head>
#     <body>
#         <h1 style="color: red;">This is a test page</h1>
#     </body>
#     </html>
#     """

@app.route('/')
def index():
    return render_template('index.html')

from caption_generator import generate_caption

# Create an instance of the caption generator
caption_generator = generate_caption()

@app.route('/generate_caption', methods=['POST'])
def process_image():
    try:
        data = request.json
        image_data = data['image'].split(',')[1]  # Remove the data:image/jpeg;base64 part
        song = data['song']
        
        # Convert base64 to temporary image file
        image_bytes = base64.b64decode(image_data)
        
        # Create a temporary file
        temp_image = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        temp_image_path = temp_image.name
        temp_image.close()
        
        # Save the image to the temporary file
        with open(temp_image_path, 'wb') as f:
            f.write(image_bytes)
        
        # Generate captions using your caption generator
        captions, mood, raw_caption, enhanced_caption = caption_generator.generate_captions(temp_image_path, song)
        
        # Clean up the temporary file
        os.unlink(temp_image_path)
        
        # Return the first caption (or a preferred one)
        selected_caption = captions[0] if captions else "No caption could be generated"
        
        return jsonify({
            'success': True,
            'caption': selected_caption,
            'allCaptions': captions,
            'mood': mood
        })
    except Exception as e:
        print(f"Error generating caption: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # Write the HTML to a file
    with open('templates/index.html', 'w') as f:
        # Your HTML content here - you'd need to save the HTML from the first artifact
        f.write('''<!DOCTYPE html>
<html lang="en">
<!-- Copy the entire HTML content from the first artifact here -->
</html>''')
    
    app.run(debug=True)