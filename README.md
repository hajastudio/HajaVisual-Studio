# FastAPI + React Full-Stack Template

A modern full-stack web application template using FastAPI for the backend and React for the frontend, optimized for Replit development.

## 🚀 Features

- **Backend**: FastAPI with async support, automatic API documentation, and CORS middleware
- **Frontend**: React with Vite for fast development, Chakra UI for components
- **Development**: Hot reload for both backend and frontend
- **API Documentation**: Interactive docs at `/docs` endpoint
- **Modern Stack**: TypeScript support, ES modules, and modern React patterns

## 📁 Project Structure

```
fastapi-react-template/
├── backend/                 # FastAPI backend
│   ├── main.py             # Application entry point
│   ├── requirements.txt    # Python dependencies
│   └── app/
│       ├── __init__.py
│       └── api.py          # API routes and FastAPI app
├── frontend/               # React frontend
│   ├── package.json        # Node.js dependencies
│   ├── vite.config.js      # Vite configuration
│   ├── index.html          # HTML template
│   └── src/
│       ├── main.jsx        # React entry point
│       ├── App.jsx         # Main App component
│       └── components/     # React components
├── dev.sh                  # Development script
└── README.md               # This file
```

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern, fast web framework for Python
- **Uvicorn** - ASGI server for FastAPI
- **Python 3.11** - Programming language

### Frontend
- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Chakra UI** - Component library
- **Node.js 20** - Runtime environment

## 🏃‍♂️ Getting Started

### Development Mode

The easiest way to run both servers:

```bash
./dev.sh
```

This will start:
- **Backend** on `http://localhost:8000`
- **Frontend** on `http://localhost:5173`

### Individual Servers

**Backend only:**
```bash
cd backend
python main.py
```

**Frontend only:**
```bash
cd frontend
npm run dev
```

## 📋 API Endpoints

### Available Routes

- `GET /` - Welcome message
- `GET /api/health` - Health check
- `GET /api/todos` - Sample todo list
- `GET /docs` - Interactive API documentation
- `GET /redoc` - Alternative API documentation

### Example API Usage

```javascript
// Fetch todos from frontend
const response = await fetch('http://localhost:8000/api/todos');
const data = await response.json();
console.log(data.data); // Array of todos
```

## 🔧 Configuration

### Backend Configuration
- **Host**: `0.0.0.0` (accessible from all interfaces)
- **Port**: `8000`
- **Reload**: Enabled for development

### Frontend Configuration
- **Host**: `0.0.0.0`
- **Port**: `5173`
- **Hot Reload**: Enabled

### CORS Settings
The backend is configured to accept requests from:
- `http://localhost:5173` (frontend dev server)
- `https://*.replit.dev` (Replit domains)
- `https://*.repl.co` (legacy Replit domains)

## 🎨 Frontend Features

- **Chakra UI Components** - Pre-styled, accessible components
- **Modern React Patterns** - Hooks, functional components
- **Responsive Design** - Mobile-friendly layouts
- **API Integration** - Connected to FastAPI backend

## 🐍 Backend Features

- **Automatic API Documentation** - FastAPI generates interactive docs
- **Type Hints** - Full Python type annotation support
- **Async Support** - High-performance async/await patterns
- **Data Validation** - Pydantic models for request/response validation

## 📦 Dependencies

### Python Dependencies
```
fastapi==0.115.7
uvicorn[standard]==0.34.0
python-multipart==0.0.6
```

### Node.js Dependencies
```
react@^18.3.1
react-dom@^18.3.1
@chakra-ui/react@^3.4.0
@emotion/react@^11.14.0
@emotion/styled@^11.14.0
vite@^5.0.8
@vitejs/plugin-react@^4.2.1
```

## 🚀 Next Steps

1. **Add Authentication** - Implement JWT tokens or OAuth
2. **Database Integration** - Connect to PostgreSQL or SQLite
3. **API Expansion** - Add CRUD operations for your data models
4. **Styling** - Customize Chakra UI theme or add custom CSS
5. **Testing** - Add pytest for backend and Jest for frontend
6. **Deployment** - Configure for production deployment

## 🤝 Contributing

Feel free to modify this template for your specific needs. The structure is designed to be flexible and extensible.

## 📄 License

This template is provided as-is for educational and development purposes.