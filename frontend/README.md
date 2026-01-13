# Frontend - Caring Hospital Hub

React + TypeScript frontend application for the hospital management system.

## Tech Stack

- **React 18.3.1** - UI library
- **TypeScript 5.8.3** - Type safety
- **Vite 5.4.19** - Build tool
- **Tailwind CSS 3.4.17** - Styling
- **shadcn/ui** - Component library
- **TanStack Query 5.83** - Data fetching
- **React Router v6.30** - Routing
- **Supabase Client** - Backend integration

## Getting Started

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run linter
npm run lint
```

## Project Structure

```
src/
├── components/          # Reusable components
│   ├── ui/             # shadcn/ui base components
│   ├── appointments/   # Appointment booking components
│   ├── chatbot/        # AI chatbot widget
│   ├── dashboard/      # Dashboard widgets
│   ├── doctor/         # Doctor-specific components
│   ├── patients/       # Patient management components
│   ├── pharmacy/       # Pharmacy components
│   └── layout/         # Layout components (Navbar, etc.)
├── hooks/              # Custom React hooks
│   ├── useAuth.tsx     # Authentication hook
│   ├── useChatbot.ts   # Chatbot logic
│   ├── useVoiceInput.ts # Voice recognition
│   └── ...
├── pages/              # Route pages
│   ├── Index.tsx       # Home/Dashboard
│   ├── Auth.tsx        # Login/Signup
│   ├── Patients.tsx    # Patient management
│   ├── Doctors.tsx     # Doctor listing
│   ├── Appointments.tsx # Appointments
│   ├── DoctorDashboard.tsx # Doctor interface
│   ├── PatientProfile.tsx  # Patient profile
│   └── Pharmacy.tsx    # Pharmacy store
├── integrations/       # External integrations
│   └── supabase/       # Supabase client & types
├── lib/                # Utilities
│   ├── utils.ts        # Helper functions
│   └── orderNotifications.ts # Notification helpers
├── App.tsx             # App component with routing
├── main.tsx            # Entry point
└── index.css           # Global styles
```

## Key Features

### Patient Features
- User registration and authentication
- Book appointments with doctors
- View appointment history
- Access medical records
- Real-time queue tracking
- AI chatbot assistance with voice input
- Online pharmacy ordering
- Prescription management

### Doctor Features
- Doctor dashboard
- Real-time patient queue management
- Appointment scheduling
- Create digital prescriptions
- Patient records access
- Call next patient system

### Common Features
- Multi-language support
- Voice input for chatbot
- Real-time notifications
- Responsive design
- Accessibility features
- Dark mode support

## Environment Variables

Create a `.env` file:

```env
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

## Available Scripts

- `npm run dev` - Start development server (default port: 8080)
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Component Library

This project uses shadcn/ui components. To add new components:

```bash
npx shadcn-ui@latest add [component-name]
```

## Styling

Tailwind CSS is used for styling. Configuration is in `tailwind.config.ts`.

Custom CSS variables are defined in `src/index.css` for theming.
