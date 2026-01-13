# Backend - Caring Hospital Hub

Supabase backend configuration and Edge Functions for the hospital management system.

## Tech Stack

- **Supabase** - Backend-as-a-Service
  - PostgreSQL database
  - Authentication
  - Real-time subscriptions
  - Row Level Security (RLS)
  - Edge Functions (Deno runtime)

## Project Structure

```
supabase/
├── config.toml          # Supabase configuration
├── functions/           # Edge Functions (serverless)
│   ├── hospital-chatbot/       # AI chatbot with tool calling
│   ├── analyze-symptoms/       # Symptom analysis
│   ├── send-appointment-notification/
│   ├── send-order-notification/
│   └── send-queue-notification/
└── migrations/          # Database schema migrations
    ├── 20251225155330_*.sql  # Initial schema
    ├── 20251225155424_*.sql  # Updates
    ├── 20251225162644_*.sql  # More updates
    ├── 20251225165521_*.sql  # Pharmacy tables
    └── 20251225171932_*.sql  # Final updates
```

## Database Schema

### Core Tables

**User Management:**
- `profiles` - User profile information
- `user_roles` - Role assignments (admin/doctor/patient)

**Medical Staff:**
- `doctors` - Doctor profiles with specialty, ratings, availability

**Patients:**
- `patients` - Patient demographic and contact information

**Appointments:**
- `appointments` - Scheduled appointments
- `queue_tokens` - Real-time queue management system

**Prescriptions:**
- `prescriptions` - Doctor-issued prescriptions
- `prescription_items` - Individual medicines in prescriptions

**Pharmacy:**
- `medicines` - Medicine inventory
- `pharmacies` - Pharmacy information
- `pharmacy_orders` - Customer orders
- `pharmacy_order_items` - Order line items

### Security

All tables use **Row Level Security (RLS)** with policies:
- Users can only view their own data
- Doctors can view their assigned patients
- Admins have broader access
- Public read access for doctor listings

## Edge Functions

### 1. hospital-chatbot
AI-powered chatbot with function calling capabilities.

**Tools:**
- `book_appointment` - Schedule appointments
- `get_available_slots` - Check doctor availability
- `get_queue_status` - Real-time queue position
- `search_doctors` - Find doctors by specialty

### 2. analyze-symptoms
Analyzes patient symptoms and provides recommendations.

### 3. send-appointment-notification
Sends appointment reminders via email/SMS.

### 4. send-order-notification
Notifies patients about pharmacy order updates.

### 5. send-queue-notification
Real-time queue status notifications.

## Setup

### Prerequisites
- Supabase CLI installed
- Supabase project created

### Installation

```bash
# Install Supabase CLI
npm install -g supabase

# Login to Supabase
supabase login

# Initialize Supabase (if needed)
supabase init

# Link to your project
supabase link --project-ref your-project-ref
```

### Database Migrations

```bash
# Run all migrations
supabase db push

# Create a new migration
supabase migration new migration_name

# Reset database (WARNING: deletes all data)
supabase db reset
```

### Edge Functions

```bash
# Deploy all functions
supabase functions deploy

# Deploy specific function
supabase functions deploy hospital-chatbot

# Test function locally
supabase functions serve hospital-chatbot

# View function logs
supabase functions logs hospital-chatbot
```

### Environment Variables

Edge Functions require these secrets:

```bash
# Set secrets
supabase secrets set LOVABLE_API_KEY=your_key
supabase secrets set SUPABASE_URL=your_url
supabase secrets set SUPABASE_SERVICE_ROLE_KEY=your_key

# List secrets
supabase secrets list
```

## Real-time Subscriptions

The system uses Supabase Realtime for:
- Queue updates
- Appointment notifications
- Order status changes
- Doctor availability

Enable Realtime on tables:
```sql
ALTER PUBLICATION supabase_realtime ADD TABLE queue_tokens;
ALTER PUBLICATION supabase_realtime ADD TABLE appointments;
ALTER PUBLICATION supabase_realtime ADD TABLE pharmacy_orders;
```

## API Endpoints

Base URL: `https://your-project.supabase.co`

### Authentication
- POST `/auth/v1/signup` - Register user
- POST `/auth/v1/token?grant_type=password` - Login
- POST `/auth/v1/logout` - Logout

### Database (via PostgREST)
- GET `/rest/v1/doctors` - List doctors
- GET `/rest/v1/appointments` - Get appointments
- POST `/rest/v1/appointments` - Create appointment
- PATCH `/rest/v1/queue_tokens` - Update queue

### Edge Functions
- POST `/functions/v1/hospital-chatbot` - Chat with bot
- POST `/functions/v1/analyze-symptoms` - Analyze symptoms

## Development

### Local Development

```bash
# Start Supabase locally
supabase start

# Access services:
# - PostgreSQL: postgresql://postgres:postgres@localhost:54322/postgres
# - Studio: http://localhost:54323
# - API: http://localhost:54321

# Stop services
supabase stop
```

### Testing Functions

```bash
# Invoke function locally
curl -i --location --request POST 'http://localhost:54321/functions/v1/hospital-chatbot' \
  --header 'Authorization: Bearer YOUR_ANON_KEY' \
  --header 'Content-Type: application/json' \
  --data '{"message": "I have a headache"}'
```

## Monitoring

- **Database**: Use Supabase Dashboard for query performance
- **Edge Functions**: Check function logs for errors
- **Real-time**: Monitor active connections in Dashboard

## Security Best Practices

1. Always use RLS policies
2. Never expose service role key in frontend
3. Validate all inputs in Edge Functions
4. Use prepared statements to prevent SQL injection
5. Rotate secrets regularly
6. Monitor API usage for anomalies
