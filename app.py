from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
from werkzeug.utils import secure_filename
from google import genai
from google.genai import types
from dotenv import load_dotenv
import markdown

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-this")
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

PROMPT = """You are an expert in database design. Look at this ER (Entity-Relationship) diagram and explain it in plain English for a student audience.

Structure your answer in two clearly labeled sections:

Entities:
List each entity and its attributes (mark the primary key).

Relationships:
Explain how the entities are connected and the cardinality of each relationship (one-to-one, one-to-many, or many-to-many).

Keep the language simple and avoid technical jargon where possible."""

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def read_image(filepath):
    with open(filepath, "rb") as f:
        image_bytes = f.read()
    ext = filepath.rsplit('.', 1)[1].lower()
    mime_type = "image/png" if ext == "png" else "image/jpeg"
    return image_bytes, mime_type

def get_explanation(filepath):
    image_bytes, mime_type = read_image(filepath)
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            PROMPT
        ]
    )
    return response.text

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'diagram' not in request.files:
        return redirect(url_for('index'))

    file = request.files['diagram']

    if file.filename == '':
        return redirect(url_for('index'))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)

        # Save to /tmp (writable on Render free tier)
        filepath = os.path.join('/tmp', filename)
        file.save(filepath)

        # Also save to static/uploads if running locally
        local_upload = os.path.join('static', 'uploads', filename)
        try:
            os.makedirs('static/uploads', exist_ok=True)
            file.stream.seek(0)
            file.save(local_upload)
            image_url = url_for('static', filename='uploads/' + filename)
        except Exception:
            # On Render, serve image from /tmp via a route
            image_url = url_for('serve_image', filename=filename)

        try:
            raw_explanation = get_explanation(filepath)
            explanation = markdown.markdown(raw_explanation)
            session['current_image'] = filename
            session['current_explanation'] = raw_explanation
        except Exception as e:
            explanation = f"<p>Something went wrong while analyzing the diagram: {e}</p>"

        return render_template('result.html', image_url=image_url, image_filename=filename, explanation=explanation)

    return redirect(url_for('index'))

@app.route('/image/<filename>')
def serve_image(filename):
    from flask import send_from_directory
    return send_from_directory('/tmp', filename)

@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    question = data.get('question', '').strip()

    if not question:
        return jsonify({'answer': 'Please type a question.'})

    filename = session.get('current_image')
    if not filename:
        return jsonify({'answer': 'No diagram found. Please upload one first.'})

    filepath = os.path.join('/tmp', filename)
    if not os.path.exists(filepath):
        return jsonify({'answer': 'Image not found. Please upload the diagram again.'})

    try:
        image_bytes, mime_type = read_image(filepath)

        followup_prompt = f"""You are a friendly database tutor helping a student understand the ER diagram in the image.

They already received this explanation:
{session.get('current_explanation', '')}

Now they're asking: "{question}"

Answer clearly and simply, referring back to the diagram where relevant. Keep it to a few short paragraphs."""

        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                followup_prompt
            ]
        )
        return jsonify({'answer': markdown.markdown(response.text)})
    except Exception as e:
        return jsonify({'answer': f'Something went wrong: {e}'})

if __name__ == '__main__':
    os.makedirs('static/uploads', exist_ok=True)
    app.run(debug=True)