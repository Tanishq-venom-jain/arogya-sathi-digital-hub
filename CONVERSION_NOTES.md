# Conversion Notes: Express.js to FastAPI

This document lists sections that could not be directly translated and why.

## Successfully Converted

### 1. Project Structure
- ✅ Express app structure → FastAPI app structure
- ✅ Routes → Routers (app/routers/)
- ✅ Middleware → FastAPI middleware (app/middleware/)
- ✅ Controllers/Logic → Services (app/services/)
- ✅ Models/Types → Pydantic Models (app/models/)
- ✅ Utils → Utils (app/utils/)

### 2. Core Features
- ✅ Express app setup → FastAPI app with lifespan events
- ✅ Express middleware (cors, error handler) → FastAPI middleware
- ✅ Express routes → FastAPI routers with dependencies
- ✅ JWT authentication → python-jose JWT
- ✅ Request/Response handling → Pydantic models
- ✅ Async/await → Python async functions

### 3. Database
- ✅ In-memory storage (can be replaced with MongoDB/Motor or SQLAlchemy)
- ✅ Mock data initialization → init_db() function

## Partially Converted / Notes

### 1. Error Handling
**Express:** Uses middleware chain with `next()` callback
**FastAPI:** Uses exception handlers (add_exception_handler)

The conversion uses FastAPI's exception handler pattern instead of Express middleware chain. Error responses are formatted consistently with Express-style JSON structure.

### 2. Authentication Middleware
**Express:** `app.use(authMiddleware)` applied globally
**FastAPI:** Uses `Depends()` on individual routes

FastAPI's dependency injection is more explicit - auth is applied per-route using `Depends(get_current_user)` rather than global middleware.

### 3. Request/Response Objects
**Express:** `req.body`, `req.params`, `req.query`
**FastAPI:** Pydantic models and path/query parameters

FastAPI automatically parses and validates request data using Pydantic models, eliminating the need for manual parsing.

### 4. Database Connection
**Express:** Mongoose/MongoDB or MySQL connection pooling
**FastAPI:** Currently using in-memory storage

The database layer uses in-memory Python dictionaries. To use actual databases:
- **MongoDB:** Replace with Motor (async MongoDB driver)
- **SQL:** Replace with SQLAlchemy + async driver (asyncpg for PostgreSQL, aiomysql for MySQL)

### 5. File Uploads
**Express:** `multer` middleware
**FastAPI:** `File` and `UploadFile` from fastapi

FastAPI has built-in file upload support. The reports router includes file upload endpoints but file handling logic needs implementation.

### 6. Environment Variables
**Express:** `process.env`
**FastAPI:** `python-dotenv` + `os.getenv()`

Environment variables are loaded using `python-dotenv` (equivalent to Express dotenv).

## Cannot Be Directly Translated

### 1. Express Middleware Chain
**Express:** Sequential middleware execution with `next()`
**FastAPI:** Dependency injection system

FastAPI doesn't have middleware chains like Express. Instead, it uses dependency injection where dependencies are resolved before route execution.

### 2. Express `app.use()` Pattern
**Express:** Global middleware applied to all routes
**FastAPI:** Middleware applied via `add_middleware()` or per-route dependencies

Some Express patterns like `app.use('/api', router)` are replaced with `app.include_router(router, prefix="/api")`.

### 3. Express `req.res` Pattern
**Express:** Request and response objects with methods like `res.json()`, `res.status()`
**FastAPI:** Return dictionaries/Pydantic models directly

FastAPI automatically serializes return values to JSON. Status codes are set via HTTPException or response model.

### 4. Express Session Management
**Express:** `express-session` with store
**FastAPI:** No built-in session support (stateless by design)

If sessions are needed, use `starlette-session` or implement JWT-only auth (as done in this conversion).

### 5. Express Template Rendering
**Express:** `res.render()` for server-side templates
**FastAPI:** Not included (API-only)

FastAPI is designed as an API framework. For template rendering, use Jinja2Templates from `fastapi.templating`.

## Missing Features (Not in Original Frontend)

The following features might be needed but weren't in the original Express codebase:
- File upload handling for medical report images
- QR code image generation (currently returns string)
- Email notifications
- WebSocket support for real-time updates
- Rate limiting
- Request logging/monitoring

## Running the Application

### Development
```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env

# Run the server
python main.py
# OR
uvicorn main:app --reload --host 0.0.0.0 --port 3000
```

### Production
```bash
uvicorn main:app --host 0.0.0.0 --port 3000 --workers 4
```

## API Documentation

FastAPI automatically generates interactive API documentation:
- Swagger UI: `http://localhost:3000/docs`
- ReDoc: `http://localhost:3000/redoc`

## Next Steps

1. Replace in-memory database with actual database (MongoDB/Motor or SQLAlchemy)
2. Implement file upload handling for medical report images
3. Add QR code image generation using `qrcode` library
4. Add proper password hashing with bcrypt
5. Add rate limiting
6. Add request logging
7. Add unit tests
8. Add database migrations (if using SQL)

