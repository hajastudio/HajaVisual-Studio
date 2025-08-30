# FastAPI + React Full-Stack Template

## Overview

This project is a modern full-stack web application template combining FastAPI (Python) for the backend and React for the frontend. The template is optimized for Replit development and provides a solid foundation for building web applications with a RESTful API backend and a modern React frontend.

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

### August 30, 2025 - Full-Stack Deployment Fix
- **Fixed deployment issue**: Resolved module import error 'app.api:app' 
- **Frontend integration**: Configured FastAPI to serve React build files
- **SPA routing**: Added catch-all routes for React client-side routing
- **Production build**: Successfully created optimized React build
- **Dependencies fixed**: Resolved Fabric.js and TailwindCSS import issues

## System Architecture

The project follows a modern full-stack architecture with clear separation of concerns:

### Backend (FastAPI)
- **Framework**: FastAPI with uvicorn ASGI server
- **Language**: Python 3.11 with type hints
- **API Documentation**: Automatic OpenAPI/Swagger documentation
- **CORS**: Configured for cross-origin requests from frontend
- **Port**: 8000 with hot reload enabled

### Frontend (React)
- **Framework**: React 18 with functional components and hooks
- **Build Tool**: Vite for fast development and building
- **UI Library**: Chakra UI for component styling
- **Port**: 5173 with hot module replacement

### Development Workflow
- **Concurrent Development**: Both servers run simultaneously
- **Hot Reload**: Automatic restart on file changes
- **API Integration**: Frontend configured to communicate with backend
- **Development Script**: Single command to start both servers

## External Dependencies

### Current Dependencies

**Python Backend:**
- FastAPI 0.115.7 - Modern web framework
- Uvicorn 0.34.0 - ASGI server with hot reload
- Python-multipart 0.0.6 - File upload support

**Node.js Frontend:**
- React 18.3.1 - UI library
- Vite 5.0.8 - Build tool and dev server
- Chakra UI 3.4.0 - Component library
- Emotion - CSS-in-JS styling

### Development Environment
- **Runtime**: Python 3.11 and Node.js 20
- **Package Managers**: pip for Python, npm for Node.js
- **Development Tools**: Concurrent script execution, hot reload

### Future Integration Possibilities
- **Database**: PostgreSQL (Replit built-in), SQLite, or MongoDB
- **Authentication**: JWT tokens, OAuth providers, or session-based
- **Deployment**: Replit hosting, Vercel, or cloud platforms
- **Additional APIs**: Based on application requirements

The template provides a solid foundation ready for extending with additional features and services.