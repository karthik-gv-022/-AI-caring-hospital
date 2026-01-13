# 🚀 Quick Start Guide

## Project Structure

```
caring-hospital-hub/
├── 📁 frontend/          React + TypeScript application
├── 📁 backend/           Supabase backend services
└── 📄 README.md          Main documentation
```

## Run the Project

### Frontend (Development Server)
```bash
cd frontend
npm install
npm run dev
```
Access at: http://localhost:8080

### Backend (Supabase)
```bash
cd backend
supabase start          # Local development
supabase db push        # Apply migrations
supabase functions deploy  # Deploy functions
```

## Environment Setup

1. Copy `.env.example` to `.env`
2. Add your Supabase credentials:
   ```env
   VITE_SUPABASE_URL=your_project_url
   VITE_SUPABASE_ANON_KEY=your_anon_key
   ```

## Key Commands

| Command | Description |
|---------|-------------|
| `cd frontend && npm run dev` | Start frontend dev server |
| `cd frontend && npm run build` | Build frontend for production |
| `cd backend && supabase start` | Start local Supabase |
| `cd backend && supabase db push` | Apply database migrations |

## Documentation

- 📖 [Frontend README](./frontend/README.md) - Detailed frontend documentation
- 📖 [Backend README](./backend/README.md) - Database schema and Edge Functions
- 📖 [Main README](./README.md) - Complete project overview

## Technologies

**Frontend:** React, TypeScript, Vite, Tailwind CSS, shadcn/ui  
**Backend:** Supabase (PostgreSQL, Auth, Real-time, Edge Functions)

## Default Credentials (Development)

After running migrations, you can create test accounts:
- Role: Patient/Doctor/Admin
- Check `backend/supabase/migrations/` for sample data

---

🏥 **Caring Hospital Hub** - Modern Hospital Management System
