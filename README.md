# CareerCompass — AI Career Guidance Chatbot (Gemini + Flask)

## Features
- Gemini API generates conversational career guidance and up to three career suggestions.
- Each suggestion can include a description, matched interests, skills and a learning roadmap.
- Local rule-based career matching automatically takes over if the API key is missing, the network is unavailable, or Gemini returns an error.
- API key is read from `.env`; it is never placed in browser JavaScript.
- `/health` endpoint reports whether a Gemini key is configured.

## 1. Requirements
- Python 3.10 or newer
- Internet connection for Gemini responses
- A Gemini API key from Google AI Studio: https://aistudio.google.com/app/apikey

## 2. Setup (Windows / VS Code)
Open this project folder in VS Code, then run:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

## 3. Configure Gemini API
1. Copy `.env.example` and rename the copy to `.env`.
2. Open `.env` and replace the placeholder with your own key:

```env
GEMINI_API_KEY=your_real_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```
3. Save the file. Do not share your key or upload `.env` to GitHub.

The project does not include a paid API key. Gemini API availability, quotas and charges depend on your Google AI Studio account and current plan.

## 4. Run

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser. Stop the server with Ctrl+C.

## 5. Verify it is running
Open http://127.0.0.1:5000/health. You should see `"status":"ok"` and `"gemini_configured":true` after configuring the key.

Try these messages:
- `I am an MCA student and I know Python and Java. Which careers suit me?`
- `I enjoy biology, chemistry and helping people. What careers can I explore?`
- `I like mathematics, statistics, Python and Power BI.`
- `I am interested in cybersecurity, Linux and networking.`
- `I am confused between UI/UX design and frontend development.`

## Troubleshooting
- `gemini_configured:false`: check that `.env` is in the same folder as `app.py`, the variable is exactly `GEMINI_API_KEY`, and you restarted Flask.
- Gemini/network/API error: check internet access, key validity, API access and quota. The app will use local matching as a fallback.
- `ModuleNotFoundError`: activate the virtual environment and run `python -m pip install -r requirements.txt`.
- Port 5000 in use: close the other Flask process or set `PORT=5001` before running.

## How it works
Browser (HTML/CSS/JavaScript) → Flask `/chat` endpoint → Gemini API → validated JSON response → chat UI. If Gemini cannot be called, Flask uses its built-in career keyword matcher. The API key stays on the server.

This is an educational prototype. Recommendations are exploratory and should not be treated as guaranteed career or employment advice.


## Chat history and follow-up questions

- Recent messages are saved in this browser using local storage and restored when you reopen the page in the same browser.
- The latest conversation messages are sent to Gemini as context, so follow-up questions can refer to earlier messages.
- Use the **Reset** button to clear the saved conversation.
- Chat history is stored in the browser, not in a central database; clearing browser site data will remove it.
