# AtlasAI | CodeAlpha Python internship

## Free public demo

Run `pip install -r requirements.txt` and `python demo.py`, then visit http://localhost:10000. Render uses render.yaml from the repository root. The demo uses the assignment logic, needs no credentials and keeps each visitor’s session in their page until refresh. The private extension below uses separate provider accounts and may incur charges.


## Task 4 · Offline assignment

Run `python chatbot.py` or double-click **Run_Offline.bat** on Windows with Python 3 installed. No keys or packages are needed for this version.

Type hello, how are you?, pizza and bye. The program normalizes the input, selects a predefined response and exits on bye.

## Web application

The extension streams OpenAI replies, saves conversations and supports optional web search. Run Start.cmd on Windows and open http://127.0.0.1:8765/ in a browser on the same computer.
The web version requires internet access and the provider credentials below. Its live integrations require account-level verification.


## Windows setup

1. Install Python 3.12 from https://www.python.org/downloads/windows/ if needed.
2. Extract the entire ZIP. Double-click Start.cmd. On first launch it opens .env in Notepad.
3. Follow the settings instructions below. Save and close Notepad. The launcher installs
   dependencies into a private environment. Keep the terminal running.
4. Open http://127.0.0.1:8765/ if the page does not open automatically.
5. To change settings, edit .env in this folder and restart. Stop with Ctrl+C.

## Settings and first test

Create an API key at https://platform.openai.com/api-keys and enable API billing.
Paste the key after OPENAI_API_KEY= in the settings window. The model is configurable.
Send a question, then ask a follow-up. Enable Search the web for current information.
Web searches and model calls can incur charges. Check the sources shown after the answer.
The server sends your preferences, question and up to 16 recent messages to OpenAI.
Saved conversations stay on this server until deleted. Personal instructions guide future
answers. They do not train a model. The app displays plain text and source links.
This is a general assistant extension beyond the rule-based CodeAlpha task.

## Always-on private hosting

Use one instance on a persistent server. From this directory copy settings.example to
.env and fill in the keys. Add APP_PASSWORD with a unique random password of at least
16 characters and PUBLIC_HOST with your exact hostname, without a scheme or port.
Run these commands from this folder on a Docker host.

```sh
docker build -t atlasai .
docker run -d --name atlasai --restart unless-stopped --env-file .env -v atlasai_data:/app/data -p 127.0.0.1:8765:8765 atlasai
```

Use an HTTPS reverse proxy on the same host, preserve the Host header, disable response
buffering and set a 180-second read timeout. Sign in as admin with APP_PASSWORD.
All sessions share one private account. Keep .env and data/ private. Back up the data
volume securely. Monitor uptime, disk and provider quotas. Test restart, recovery and
live provider access before relying on it. Closing a browser leaves the server running.
Powering off a local PC stops its services. Never upload .env or data/ to GitHub.

## Railway setup

Deploy this folder as one Docker service. Keep one replica and disable sleep.
Mount persistent storage at /app/data with write permissions for UID 10001.
Set APP_PASSWORD to a unique random password of 16 or more characters and add
the provider settings from settings.example as Railway variables. Generate a public
HTTPS domain, sign in as admin and check /health after deployment. The health
endpoint requires the same password and only reports process and configuration
status. Verify a real request and persistence after restarting the service.
