# AI SDK Python Streaming Preview (React + Django)

This template demonstrates the usage of [Data Stream Protocol](https://sdk.vercel.ai/docs/ai-sdk-ui/stream-protocol#data-stream-protocol) to stream chat completions from a Python endpoint ([Django REST Framework](https://www.django-rest-framework.org/)) and display them using the [useChat](https://sdk.vercel.ai/docs/ai-sdk-ui/chatbot#chatbot) hook in your React application.

## Features

- **React + Vite**: Modern React frontend with Vite for fast development
- **Django REST Framework**: Python backend for AI completions
- **Vercel AI SDK v5**: Uses the latest AI SDK with transport architecture
- **Data Stream Protocol**: Real-time streaming of AI responses
- **TypeScript**: Fully typed application

## How to use

To run the example locally you need to:

1. Sign up for accounts with the AI providers you want to use (e.g., OpenAI, Anthropic).
2. Obtain API keys for each provider.
3. Set the required environment variables as shown in the `backend/.env.example` file, but in a new file called `backend/.env.local`.
4. Install dependencies:
   - For React app: `cd frontend && npm install`
   - For Python: Install [uv](https://github.com/astral-sh/uv) if you haven't already: `curl -LsSf https://astral.sh/uv/install.sh | sh`
   - Then run `cd backend && uv sync` to install Python dependencies (or `pip install -r backend/requirements.txt` as fallback).
5. Run both servers:
   - `npm run dev` from the root directory to launch both the React frontend and Django backend concurrently.
   
   Alternatively, you can run them separately:
   - `npm run react-dev` for the React frontend (runs on port 5173)
   - `npm run django-dev` for the Django backend (runs on port 8000)

## Project Structure

```
.
├── frontend/           # React + Vite frontend
│   ├── src/
│   │   ├── components/ # React components
│   │   ├── hooks/      # Custom React hooks
│   │   └── lib/        # Utility functions
│   └── vite.config.ts  # Vite config with API proxy
├── backend/            # Django backend
│   ├── django_api/     # Django project
│   │   └── api/        # Django REST API endpoints
│   ├── manage.py       # Django management script
│   └── requirements.txt # Python dependencies
└── package.json        # Root package.json for running both servers
```

## Learn More

To learn more about the technologies used:

- [AI SDK Documentation](https://sdk.vercel.ai/docs)
- [React Documentation](https://react.dev)
- [Vite Documentation](https://vite.dev)
- [Django REST Framework Documentation](https://www.django-rest-framework.org/)
