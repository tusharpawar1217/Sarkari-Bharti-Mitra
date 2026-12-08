# BharatGov AI - Frontend

Modern, multilingual React application for interacting with government recruitment notices.

## Features

- 🌐 **Multilingual Support**: English, Hindi (हिंदी), Marathi (मराठी)
- 📄 **PDF Upload**: Drag & drop PDF recruitment notices
- 🤖 **AI Extraction**: Automatic structured data extraction
- 💬 **Interactive Chat**: Ask questions about recruitment notices
- ✅ **Eligibility Checker**: Check your eligibility for positions
- 🎨 **Modern UI**: Built with React, TypeScript, and Tailwind CSS

## Tech Stack

- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **i18n**: react-i18next
- **HTTP Client**: Axios
- **Icons**: React Icons
- **File Upload**: react-dropzone
- **Notifications**: react-toastify

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Backend server running on http://localhost:8000

### Installation

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Start development server
npm run dev
```

The app will be available at http://localhost:3000

### Build for Production

```bash
# Build optimized production bundle
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/      # Reusable React components
│   │   ├── FileUpload.tsx
│   │   └── ExtractionView.tsx
│   ├── pages/           # Page components
│   ├── services/        # API service layer
│   │   └── api.ts
│   ├── hooks/           # Custom React hooks
│   ├── types/           # TypeScript type definitions
│   │   └── index.ts
│   ├── i18n/            # Internationalization
│   │   ├── index.ts
│   │   └── locales/
│   │       ├── en.json
│   │       ├── hi.json
│   │       └── mr.json
│   ├── utils/           # Utility functions
│   ├── App.tsx          # Main app component
│   ├── main.tsx         # Entry point
│   └── index.css        # Global styles
├── public/              # Static assets
├── index.html           # HTML template
├── package.json         # Dependencies
├── tsconfig.json        # TypeScript config
├── tailwind.config.js   # Tailwind config
└── vite.config.ts       # Vite config
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Environment Variables

Create a `.env` file:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Language Support

The app supports three languages:

- **English** (en)
- **Hindi** (hi) - हिंदी
- **Marathi** (mr) - मराठी

Translation files are located in `src/i18n/locales/`

## API Integration

The frontend communicates with the FastAPI backend via REST API:

- **Health Check**: `GET /api/v1/health`
- **Upload Document**: `POST /api/v1/ingestion/upload`
- **Extract Data**: `POST /api/v1/extraction/extract/{document_id}`
- **Chat**: `POST /api/v1/chat/ask`
- **Eligibility**: `POST /api/v1/eligibility/check`

## Development

### Adding a New Component

1. Create component file in `src/components/`
2. Add TypeScript types in `src/types/`
3. Add translations in `src/i18n/locales/*.json`
4. Import and use in pages

### Adding a New Language

1. Create translation file in `src/i18n/locales/{lang}.json`
2. Import in `src/i18n/index.ts`
3. Add to language selector in `App.tsx`

## Deployment

### Vercel (Recommended)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

### Docker

```bash
# Build image
docker build -t bharatgov-ai-frontend .

# Run container
docker run -p 3000:80 bharatgov-ai-frontend
```

### Static Hosting

Build and deploy the `dist/` folder to any static hosting service:

- Vercel
- Netlify
- GitHub Pages
- AWS S3 + CloudFront

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Android)

## Contributing

1. Follow TypeScript best practices
2. Use functional components with hooks
3. Add proper types for all props and state
4. Write responsive, accessible UI
5. Test in all supported languages

## License

MIT License - See LICENSE file for details
