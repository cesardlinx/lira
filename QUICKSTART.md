# LIRA Quick Start Guide

Get LIRA up and running in 5 minutes!

## Step 1: Get API Keys

You'll need:
- **Deepgram API Key**: Sign up at https://deepgram.com
- **OpenAI API Key**: Get one at https://platform.openai.com

## Step 2: Setup Backend

```bash
# Navigate to backend
cd apps/api

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
# Edit the .env file and add your actual API keys:
# DEEPGRAM_API_KEY=your_actual_key_here
# OPENAI_API_KEY=your_actual_key_here

# Start the server
uvicorn main:app --reload
```

The API should now be running at `http://localhost:8000`

## Step 3: Setup Frontend

Open a new terminal:

```bash
# Navigate to frontend
cd apps/web

# Install dependencies
npm install

# Start dev server
npm run dev
```

The frontend should now be running at `http://localhost:5173`

## Step 4: Test It Out!

1. Open your browser to `http://localhost:5173`
2. Click to upload an audio file (interview recording)
3. Wait for processing (transcription + analysis)
4. Explore the insights!

## Troubleshooting

### Backend won't start
- Make sure virtual environment is activated
- Check that environment variables are set in `.env`
- Verify Python version is 3.10+

### Frontend won't start
- Make sure Node.js is installed (v18+)
- Try deleting `node_modules` and running `npm install` again
- Check that port 5173 is not already in use

### API keys not working
- Double-check your API keys in `.env`
- Make sure there are no extra spaces or quotes
- Verify your Deepgram/OpenAI accounts are active

### Processing fails
- Check the backend terminal for error messages
- Ensure audio file is in a supported format (mp3, wav, m4a, etc.)
- Verify you have sufficient API credits

## What's Next?

- Read the full [README.md](README.md) for architecture details
- Check [CONTRIBUTING.md](CONTRIBUTING.md) to add features
- Customize the OpenAI prompt in `packages/insights/src/insights/openai_provider.py`
- Tweak the UI styling in `apps/web/src/App.css`

## Example Audio Files

For testing, you can:
- Record a mock interview on your phone
- Use sample interview recordings from the internet
- Generate a test conversation using TTS tools

Enjoy using LIRA! 🚀

