# PersonaLearn

A Python Flask-based AI Tutoring Agent.

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
2. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Unix/MacOS: `source venv/bin/activate`
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up `.env`:
   - Add your `GOOGLE_API_KEY` to the `.env` file.
5. Run the application:
   ```bash
   python app.py
   ```

## Structure

- `app.py`: Main entry point.
- `agent/`: Contains AI logic.
  - `core.py`: Gemini integration.
  - `tools.py`: Tool definitions.
