# React + Django AI SDK Streaming App

This is a React application built with Vite that demonstrates streaming chat completions from a Django REST Framework backend using the Vercel AI SDK's Data Stream Protocol.

## Features

- **React + Vite**: Modern React setup with Vite for fast development
- **Vercel AI SDK**: Uses `@ai-sdk/react` with `useChat` hook for streaming chat
- **Django Backend**: Connects to Django REST Framework API for AI completions
- **Data Stream Protocol**: Implements the Data Stream Protocol for real-time streaming
- **Tailwind CSS**: Styled with Tailwind CSS and shadcn/ui components
- **TypeScript**: Fully typed with TypeScript

## Setup

### Install Dependencies

```bash
npm install
```

### Development

1. Start the Django backend server (from the project root):
   ```bash
   python manage.py runserver 8000
   ```

2. Start the React development server:
   ```bash
   npm run dev
   ```

The React app will be available at `http://localhost:5173` (or the port Vite assigns) and will proxy API requests to `http://127.0.0.1:8000/api`.

## Project Structure

```
react-app/
├── src/
│   ├── components/        # React components
│   │   ├── ui/           # UI primitives (Button, Textarea)
│   │   ├── chat.tsx      # Main chat component
│   │   ├── message.tsx   # Message display components
│   │   ├── multimodal-input.tsx  # Input component
│   │   └── ...
│   ├── hooks/            # Custom React hooks
│   ├── lib/              # Utility functions
│   ├── App.tsx           # Main app component
│   └── main.tsx          # Entry point
├── vite.config.ts        # Vite configuration with API proxy
└── package.json          # Dependencies
```

## Configuration

### API Proxy

The Vite configuration (`vite.config.ts`) includes a proxy that forwards `/api/*` requests to the Django backend:

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://127.0.0.1:8000',
      changeOrigin: true,
      secure: false,
    },
  },
}
```

### Path Aliases

The project uses `@/` as an alias for the `src/` directory, configured in:
- `vite.config.ts` (for Vite)
- `tsconfig.app.json` (for TypeScript)

## Key Components

### Chat Component

The main `Chat` component uses the `useChat` hook from `@ai-sdk/react`:

```typescript
const { messages, setMessages, sendMessage, status, stop } = useChat({
  id: chatId,
  api: "/api/chat",
  onError: (error: Error) => {
    // Error handling
  },
});
```

### API Endpoint

The app expects the Django backend to provide a `/api/chat` endpoint that:
- Accepts POST requests with `messages` array
- Returns Server-Sent Events (SSE) stream
- Implements the Data Stream Protocol

## Building for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Differences from Next.js Version

- Uses Vite instead of Next.js
- No server-side rendering (pure client-side React)
- Uses regular `<a>` tags instead of Next.js `Link` component
- API proxy configured in Vite instead of Next.js rewrites
- No `"use client"` directives needed (all components are client-side)

## Environment Variables

Make sure your Django backend has the necessary environment variables set (see the main project's `ENV_VARIABLES.md`).

## License

Same as the main project.
