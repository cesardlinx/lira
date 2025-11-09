# LIRA Web Frontend

React + TypeScript + Vite frontend for LIRA.

## Features

- Modern, responsive UI
- Audio file upload
- Real-time progress tracking via polling
- Interactive results display
- Audio playback with timestamp seeking
- Beautiful gradient design

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm run dev
```

The app will be available at `http://localhost:5173`

## Development

- `npm run dev` - Start dev server with HMR
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Architecture

- **React 18** with TypeScript
- **Vite** for fast development and building
- **Polling** for job status updates (polls every 2s)
- **Audio API** for playback with seek functionality

## Components

- `App.tsx` - Main application component
- `types.ts` - TypeScript type definitions (shared with backend)
- `App.css` - Styled components and animations

## API Integration

The frontend communicates with the FastAPI backend running on `localhost:8000`:

- `POST /process-audio` - Upload audio file
- `GET /runs/{run_id}` - Poll for status and results

Vite proxy is configured to forward API requests.

## Project Structure
App
├── Header
├── Main
│   ├── UploadSection (if no runId)
│   └── Results Section (if runId exists)
│       ├── ProgressIndicator
│       ├── AudioPlayer
│       ├── InsightsPanel
│       │   ├── SummarySection
│       │   ├── ChaptersSection
│       │   ├── TechnologiesSection
│       │   ├── KeyMomentsSection
│       │   └── RecruiterSignalsSection
│       └── TranscriptPanel
└── Footer