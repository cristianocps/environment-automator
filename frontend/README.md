# Cloud PC Setup - Frontend

Vue.js frontend for Cloud PC Setup SaaS platform.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Set up environment variables:
```bash
cp .env.example .env.local
# Edit .env.local with your configuration
```

3. Start the development server:
```bash
npm run dev
```

4. Build for production:
```bash
npm run build
```

5. Preview production build:
```bash
npm run preview
```

## Project Structure

```
src/
├── assets/          # Static assets (styles, images)
├── components/      # Vue components
│   ├── common/      # Shared components (Navbar, Footer)
│   ├── software/    # Software catalog components
│   ├── configuration/  # Configuration editor components
│   └── installation/   # Installation monitoring components
├── views/           # Page components
├── services/        # API service modules
├── store/           # Vuex store modules
├── utils/           # Utility functions
├── router.js        # Vue Router configuration
├── store.js         # Vuex store setup
└── main.js          # Application entry point
```

## Development

The frontend runs on http://localhost:5173 by default.

API requests are proxied to the backend at http://localhost:8000.

## Code Style

Run linter:
```bash
npm run lint
```

Format code:
```bash
npm run format
```
