# Caring Hospital Hub

A comprehensive AI-powered hospital management system built with React and FastAPI.

## 🚀 Quick Start

### Option 1: Automated Startup (Recommended)

**Windows:**
```bash
start-system.bat
```

**macOS/Linux:**
```bash
chmod +x start-system.sh
./start-system.sh
```

### Option 2: Manual Startup

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Then open: **http://localhost:8081**

## 📁 Project Structure

```
caring-hospital-hub/
├── frontend/                    # React.js Frontend
│   ├── src/
│   │   ├── api/                # API service layer ✨
│   │   ├── components/         # React components
│   │   ├── hooks/              # Custom hooks
│   │   ├── pages/              # Page components
│   │   └── ...
│   ├── .env                    # Frontend configuration
│   ├── BACKEND_INTEGRATION.md  # Integration guide
│   └── package.json
│
├── backend/                     # FastAPI Backend ✨ NEW
│   ├── routes/                 # API route handlers
│   │   ├── auth.py            # Authentication
│   │   ├── appiontment.py     # Appointments
│   │   ├── doctors.py         # Doctor management
│   │   ├── patients.py        # Patient management
│   │   ├── queue.py           # Queue management
│   │   ├── pharmacy.py        # Pharmacy orders
│   │   └── chatbot.py         # AI Chatbot
│   ├── main.py                # FastAPI app
│   ├── config.py              # Configuration
│   ├── .env                   # Backend configuration
│   ├── requirements.txt       # Python dependencies
│   ├── README_API.md          # API documentation
│   └── ...
│
├── BACKEND_SETUP_COMPLETE.md  # Setup summary
├── SYSTEM_INTEGRATION.md      # Architecture guide
├── start-system.sh            # Auto startup script
├── start-system.bat           # Windows startup script
└── README.md                  # This file
```

## 🎯 Features

### ✅ Authentication
- User signup and login
- JWT-based authentication
- Password reset and update

### ✅ Appointment Management
- Book appointments with doctors
- View available appointment slots
- Cancel appointments
- Appointment history

### ✅ Doctor Directory
- Browse doctors by specialty
- Search doctors
- View doctor details

### ✅ Patient Management
- Patient profile management
- Medical records
- Patient information

### ✅ Queue System
- Real-time queue management
- Queue position tracking
- Estimated wait times

### ✅ Pharmacy
- Browse medicines
- Order medicines
- Track pharmacy orders
- Order history

### ✅ Chatbot Assistance
- AI-powered chatbot
- Healthcare Q&A
- Appointment help

## 🔌 API Endpoints

### Authentication (`/api/auth`)
- `POST /signup` - Register
- `POST /login` - Login
- `POST /logout` - Logout
- `POST /reset-password` - Reset password
- `GET /me` - Current user

### Appointments (`/api`)
- `GET /appointments` - List appointments
- `POST /appointments` - Book appointment
- `GET /available-slots/{doctor_id}/{date}` - Available times
- `POST /appointments/{id}/cancel` - Cancel appointment

### Doctors (`/api`)
- `GET /doctors` - List doctors
- `GET /doctors/{id}` - Get doctor details
- `GET /doctors/specialties` - Get specialties

### Patients (`/api`)
- `GET /patients` - List patients
- `POST /patients` - Create patient
- `GET /patients/{id}` - Get patient details
- `GET /patients/profile` - Current patient profile

### Queue (`/api`)
- `GET /queue/{patient_id}` - Queue status
- `POST /queue/join` - Join queue
- `POST /queue/{patient_id}/leave` - Leave queue

### Pharmacy (`/api`)
- `GET /medicines` - List medicines
- `GET /pharmacy/orders` - List orders
- `POST /pharmacy/orders` - Create order
- `GET /pharmacy/orders/{id}` - Track order

### Chatbot (`/api`)
- `POST /chatbot` - Send message

## 🛠️ Technology Stack

### Frontend
- **React 18** - UI framework
- **TypeScript** → **JavaScript** (for easier maintenance)
- **Vite** - Fast build tool
- **React Router** - Navigation
- **React Query** - Data fetching
- **Shadcn UI** - Component library
- **Tailwind CSS** - Styling

### Backend
- **FastAPI** - Web framework
- **Python 3.8+** - Programming language
- **Pydantic** - Data validation
- **JWT** - Authentication
- **CORS** - Cross-origin requests

## 📚 Documentation

- **[SYSTEM_INTEGRATION.md](SYSTEM_INTEGRATION.md)** - Complete architecture guide
- **[BACKEND_SETUP_COMPLETE.md](BACKEND_SETUP_COMPLETE.md)** - Setup summary
- **[frontend/BACKEND_INTEGRATION.md](frontend/BACKEND_INTEGRATION.md)** - Frontend integration guide
- **[backend/README_API.md](backend/README_API.md)** - API reference

## 🌐 Access Points

After starting the system, you can access:

| Service | URL |
|---------|-----|
| Frontend | http://localhost:8081 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/health |

## ⚙️ Configuration

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

### Backend (.env)
```env
HOST=0.0.0.0
PORT=8000
DEBUG=True
SECRET_KEY=your-secret-key
AI_PROVIDER=gemini
```

## 📦 Installation

### Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Frontend Dependencies
```bash
cd frontend
npm install
```

## ✅ Testing

### Test API with Swagger
1. Start backend: `python -m uvicorn main:app --reload`
2. Visit: http://localhost:8000/docs
3. Try out endpoints directly in browser

### Test with cURL
```bash
# Get doctors
curl http://localhost:8000/api/doctors

# Signup
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"pass","full_name":"John"}'
```

## 🔒 Security Notes

### Development ✅
- In-memory data storage
- Simple JWT implementation
- CORS allows all origins

### Production ⚠️ (TODO)
- Replace with PostgreSQL/MongoDB
- Implement bcrypt password hashing
- Restrict CORS to frontend domain
- Add rate limiting
- Use HTTPS
- Add request validation
- Implement role-based access control
- Add comprehensive logging

## 🚢 Deployment

### Frontend
```bash
npm run build
# Deploy dist/ folder to hosting
```

### Backend
```bash
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

Or use Docker:
```bash
docker build -t caring-hospital-hub .
docker run -p 8000:8000 caring-hospital-hub
```

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 📞 Support

For issues or questions:
1. Check the documentation files
2. Review API docs at http://localhost:8000/docs
3. Check terminal logs for error messages

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [JWT Authentication](https://jwt.io/)
- [REST API Best Practices](https://restfulapi.net/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

**Happy coding! 🚀**
npm run dev
```

The frontend will be available at `http://localhost:8080`

### Backend Setup

You have **two options** for the backend:

#### Option 1: Supabase Edge Functions (TypeScript/Deno)
```sh
cd backend
supabase db push              # Apply migrations
supabase functions deploy     # Deploy functions
```

#### Option 2: Python FastAPI ⭐ Recommended for Python Developers
```sh
cd backend/python-api
pip install -r requirements.txt
cp .env.example .env          # Configure your credentials
python main.py                # Start server on http://localhost:8000
```

📖 **See [backend/python-api/README.md](backend/python-api/README.md) for Python API setup**

## Technologies Used

### Frontend
- **React 18** with TypeScript
- **Vite** - Build tool & dev server
- **Tailwind CSS** - Styling
- **shadcn/ui** - UI components
- **TanStack Query** - Server state management
- **React R (Choose One)

**Option 1: Supabase Edge Functions**
- PostgreSQL database, Auth, Real-time
- Edge Functions (TypeScript/Deno)
- Serverless deployment

**Option 2: Python FastAPI** ⭐
- **FastAPI** - Modern Python web framework
- **PostgreSQL** via Supabase client
- **Uvicorn** - ASGI server
- Support for OpenAI, Claude, Gemini APIs
- Easy to extend and customize
- **Supabase** - PostgreSQL database, Auth, Real-time, Edge Functions
- **Row Level Security (RLS)** - Data protection
- **Edge Functions** - Serverless functions (Deno)

### Key Features
- 🏥 Multi-role system (Patient, Doctor, Admin)
- 📅 Appointment scheduling
- 🤖 AI-powered chatbot with voice input
- 💊 Integrated pharmacy system
- 🎫 Real-time queue management
- 📝 Digital prescriptions
- 🔔 Real-time notifications

## Development

### Frontend Commands
```sh
cd frontend
npm run dev      # Start dev server
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
```

### Project Structure

#### Frontend (`/frontend`)
```
src/
├── components/     # Reusable UI components
│   ├── ui/        # shadcn/ui components
│   ├── chatbot/   # AI chatbot
│   ├── dashboard/ # Dashboard widgets
│   └── ...
├── pages/         # Route pages
├── hooks/         # Custom React hooks
├── lib/           # Utilities
└── integrations/  # External services
```

#### Backend (`/backend/supabase`)
```
supabase/
├── functions/     # Edge Functions (serverless)
│   ├── hospital-chatbot/
│   ├── analyze-symptoms/
│   └── ...
└── migrations/    # Database schema
```

## Environment Variables

Create a `.env` file in the root directory:

```env
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

### AI Provider Configuration

You can use different AI providers for the chatbot:

**Available Options:**
- **OpenAI** (GPT-4/GPT-3.5)
- **Anthropic Claude** 
- **Google Gemini** (Free tier available - recommended!)

To switch providers:
```env
VITE_AI_PROVIDER=gemini  # or openai, claude
```

📖 **See [CUSTOM_API_SETUP.md](CUSTOM_API_SETUP.md) for detailed instructions**

#### Quick Setup:
1. Get API key from your chosen provider
2. Set backend secret: `cd backend && supabase secrets set GEMINI_API_KEY=your_key`
3. Deploy function: `supabase functions deploy hospital-chatbot-gemini`
4. Update frontend .env: `VITE_AI_PROVIDER=gemini`
5. Restart dev server
