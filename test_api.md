# API Testing Guide - Arogya Sathi FastAPI

## Quick Test Endpoints

### 1. Health Check
```bash
GET http://localhost:3000/health
# or in browser: http://localhost:3000/health
```

### 2. Root Endpoint
```bash
GET http://localhost:3000/
# Should return: {"message": "Arogya Sathi Digital Hub API", "status": "running"}
```

### 3. Get All Doctors (No auth required)
```bash
GET http://localhost:3000/api/users/doctors
```

### 4. Login (Get JWT Token)
```bash
POST http://localhost:3000/api/auth/login
Content-Type: application/json

{
  "email": "rajiv.sharma@arogyamitra.com",
  "password": "any",  # Currently accepts any password
  "role": "doctor"
}

# Response will include:
# {
#   "success": true,
#   "data": {
#     "user": {...},
#     "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
#   }
# }
```

### 5. Get Current User (Requires Auth)
```bash
GET http://localhost:3000/api/auth/me
Authorization: Bearer YOUR_TOKEN_HERE
```

### 6. Get Patient Reports (Requires Auth)
```bash
GET http://localhost:3000/api/reports/patient/p1
Authorization: Bearer YOUR_TOKEN_HERE
```

### 7. Get Appointments (Requires Auth)
```bash
GET http://localhost:3000/api/appointments/patient/p1
Authorization: Bearer YOUR_TOKEN_HERE
```

## Using FastAPI Docs (/docs)

1. Go to http://localhost:3000/docs
2. Click on any endpoint (e.g., "POST /api/auth/login")
3. Click "Try it out"
4. Fill in the request body (for POST/PUT requests)
5. Click "Execute"
6. See the response below

## Using PowerShell/curl

### Login Example:
```powershell
$body = @{
    email = "rajiv.sharma@arogyamitra.com"
    password = "test"
    role = "doctor"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:3000/api/auth/login" `
    -Method POST `
    -Body $body `
    -ContentType "application/json"

$token = $response.data.token
Write-Host "Token: $token"
```

### Authenticated Request Example:
```powershell
$headers = @{
    Authorization = "Bearer $token"
}

$doctors = Invoke-RestMethod -Uri "http://localhost:3000/api/users/doctors" `
    -Headers $headers
```

