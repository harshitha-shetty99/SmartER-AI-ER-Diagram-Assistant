# SmartER: AI ER Diagram Assistant

An AI-powered tool that reads entity-relationship diagrams from an image and explains them in plain English — entities, attributes, relationships, and cardinality. Built with Flask and Google's Gemini Vision API.

## Why this project

Most beginner "AI projects" just call an API and print the response. This one applies that AI integration to a real DBMS concept — reading and interpreting ER diagrams — which makes it a natural talking point for interviews that touch on database design.

## Features

- **Image upload** — works with hand-drawn diagrams, whiteboard photos, or digital ER diagram exports (PNG, JPG, WEBP)
- **AI-powered breakdown** — identifies entities, attributes, and primary keys
- **Relationship analysis** — explains how entities connect and the cardinality of each relationship (1:1, 1:N, M:N)
- **Interactive Q&A** — ask follow-up questions ("what is an entity?", "why is this many-to-many?") and get answers grounded in the original diagram
- **Custom UI** — blueprint-inspired design built from scratch, themed around ER notation itself

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Flask (Python) |
| AI / Vision | Google Gemini API (`google-genai` SDK, `gemini-3.1-flash-lite`) |
| Markdown rendering | python-markdown |
| Image handling | Pillow |
| Frontend | HTML, CSS, vanilla JavaScript |

## How it works

1. The user uploads an image of an ER diagram through the web interface.
2. Flask saves the image and sends it to Gemini's vision model along with a structured prompt asking for entities and relationships.
3. Gemini returns a plain-English explanation, rendered as Markdown on the result page.
4. The user can ask follow-up questions — each one is sent back to Gemini with the original image and prior explanation for context, so answers stay grounded in the actual diagram.

## Project structure
smarter/

├── app.py                  # Flask routes and Gemini integration

├── requirements.txt

├── .env                    # API key and secret key (not committed)

├── templates/

│   ├── index.html          # Upload page

│   └── result.html         # Explanation + Q&A

└── static/

├── style.css

└── uploads/             # Uploaded diagram images (auto-created, not committed)
## Setup & installation

1. Clone the repository:
```bash
   git clone https://github.com/harshitha-shetty99/SmartER-AI-ER-Diagram-Assistant.git
   cd SmartER-AI-ER-Diagram-Assistant
```

2. Create and activate a virtual environment:
```bash
   python -m venv venv
   venv\Scripts\Activate        # Windows
   source venv/bin/activate     # Mac/Linux
```

3. Install dependencies:
```bash
   pip install -r requirements.txt
```

4. Get a free Gemini API key from [Google AI Studio](https://aistudio.google.com) and create a `.env` file:
GEMINI_API_KEY=your_key_here

SECRET_KEY=any_random_string
5. Run the app:
```bash
   python app.py
```
   Then open `http://127.0.0.1:5000` in your browser.

## Screenshots

![Upload page](screenshots/upload.png)
![Result page](screenshots/result.png)

## Possible future improvements

- Normalization check (1NF/2NF/3NF) based on extracted entities
- Downloadable PDF report of the analysis
- Drag-and-drop upload with live preview
- Deployment to a live link (Render/Railway)

## Author

Built by Harshitha Shetty, MCA student at Manipal Institute of Technology.