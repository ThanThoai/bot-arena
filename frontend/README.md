# Trading Dashboard - Frontend

Next.js frontend for the Trading Dashboard application.

## Quick Start

```bash
# With Docker
cd /home/buithoai/Desktop/work/trading-bot
docker-compose up -d frontend

# Without Docker
cd frontend
npm install
npm run dev
```

## Access

- Development: http://localhost:3000
- Production: Build with `npm run build` then `npm start`

## Project Structure

```
frontend/
├── app/                 # Next.js app directory
│   ├── dashboard/      # Dashboard page
│   ├── login/          # Login page
│   ├── profile/        # Profile page
│   └── wallet/         # Wallet details
├── components/         # React components
│   ├── ui/            # shadcn/ui components
│   └── navbar.tsx     # Navigation
├── lib/               # Utilities
│   ├── api.ts        # API client
│   ├── store.ts      # State management
│   └── utils.ts      # Helper functions
└── public/           # Static assets
```

## Environment Variables

Create `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Development

```bash
npm run dev      # Start dev server
npm run build    # Build for production
npm start        # Start production server
npm run lint     # Run linter
```

## Technologies

- Next.js 14
- React 18
- TypeScript 5
- Tailwind CSS 3
- shadcn/ui
- React Query 5
- Zustand

## Pages

- `/` - Home (redirects to dashboard or login)
- `/login` - Login page
- `/dashboard` - Main dashboard
- `/profile` - User profile and settings
- `/wallet/[id]` - Wallet details

For more details, see the main README.md

