# Audience Persona Builder & Content Recommender

An intelligent system that analyzes YouTube and TikTok audience data to create detailed viewer personas, identify content opportunities, and generate personalized content strategies.

## Features

- **Audience Persona Generation**: AI-powered clustering and analysis to create detailed viewer personas
- **Content Recommendations**: Get personalized content ideas based on audience preferences and content gaps
- **Analytics Dashboard**: Comprehensive view of channel performance and demographics
- **Competitor Analysis**: Track competitors and identify opportunities
- **Content Calendar**: Plan and schedule content with optimal posting times
- **Comment Sentiment Analysis**: Understand audience sentiment and topics
- **Export & Reports**: Generate PDF/CSV reports for personas and recommendations

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and Celery broker
- **Celery** - Background task processing
- **SQLAlchemy** - ORM
- **Anthropic Claude** - AI-powered persona and recommendation generation

### Frontend
- **React 18** with TypeScript
- **Tailwind CSS** - Styling
- **Zustand** - State management
- **React Router** - Navigation
- **Recharts** - Data visualization

### ML/AI
- **Transformers** - Sentiment analysis models
- **scikit-learn** - Clustering algorithms
- **Claude API** - Content generation

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+

### Quick Start with Docker

```bash
# Clone the repository
git clone <repository-url>
cd Audience-Persona-Builder-Content-Recommender

# Copy environment file
cp backend/.env.example backend/.env
# Edit .env with your API keys

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec backend alembic upgrade head

# Access the app
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Development Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Start PostgreSQL and Redis (using Docker)
docker-compose -f docker-compose.dev.yml up -d

# Run migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Environment Variables

Create a `.env` file in the `backend` directory:

```env
# Application
DEBUG=false
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/audience_persona
ASYNC_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/audience_persona

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2

# YouTube API
YOUTUBE_CLIENT_ID=your-youtube-client-id
YOUTUBE_CLIENT_SECRET=your-youtube-client-secret
YOUTUBE_REDIRECT_URI=http://localhost:8000/api/v1/channels/connect/youtube/callback

# TikTok API
TIKTOK_CLIENT_KEY=your-tiktok-client-key
TIKTOK_CLIENT_SECRET=your-tiktok-client-secret
TIKTOK_REDIRECT_URI=http://localhost:8000/api/v1/channels/connect/tiktok/callback

# Anthropic
ANTHROPIC_API_KEY=your-anthropic-api-key
```

## API Documentation

Once the backend is running, access the interactive API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens

#### Channels
- `GET /api/v1/channels` - List connected channels
- `GET /api/v1/channels/connect/youtube` - Connect YouTube channel
- `POST /api/v1/channels/{channel_id}/sync` - Sync channel data

#### Personas
- `GET /api/v1/personas/{channel_id}` - List personas
- `POST /api/v1/personas/{channel_id}/generate` - Generate personas

#### Recommendations
- `GET /api/v1/recommendations/{channel_id}` - List recommendations
- `POST /api/v1/recommendations/{channel_id}/generate` - Generate recommendations
- `GET /api/v1/recommendations/{channel_id}/content-gaps` - Get content gaps

#### Analytics
- `GET /api/v1/analytics/{channel_id}/overview` - Analytics overview
- `GET /api/v1/analytics/{channel_id}/demographics` - Demographics data

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/    # API routes
│   │   ├── core/                # Config, security, dependencies
│   │   ├── db/                  # Database setup
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   └── services/            # Business logic
│   │       ├── ml/              # ML services
│   │       └── external/        # External API integrations
│   ├── alembic/                 # Database migrations
│   └── tests/                   # Backend tests
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── hooks/               # Custom hooks
│   │   ├── services/            # API services
│   │   └── types/               # TypeScript types
│   └── public/                  # Static assets
└── docker/                      # Docker configuration
```

## Subscription Tiers

### Free
- 1 channel
- 3 personas
- 5 recommendations/month

### Pro ($29/month)
- 3 channels
- Unlimited personas
- 50 recommendations/month
- Competitor tracking

### Agency ($99/month)
- 10 channels
- Everything in Pro
- White-label reports
- API access

## Running Background Tasks

Start Celery worker and beat scheduler:

```bash
# Worker
celery -A celery_app worker --loglevel=info

# Beat scheduler (for periodic tasks)
celery -A celery_app beat --loglevel=info
```

## Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## Deployment

### Production with Docker

```bash
# Build and start
docker-compose -f docker-compose.yml up -d --build

# View logs
docker-compose logs -f
```

### Manual Deployment

1. Set up PostgreSQL and Redis instances
2. Configure environment variables
3. Run database migrations
4. Start the backend with gunicorn
5. Build and serve the frontend with nginx

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

MIT License
