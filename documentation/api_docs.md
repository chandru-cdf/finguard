# FinGuard – Phase 2 API Documentation

## Base URL
```
http://127.0.0.1:5000/api/v1
```

## Authentication & Headers

Protected endpoints require a JSON Web Token (JWT) passed in the HTTP Authorization header:
```http
Authorization: Bearer <your_jwt_access_token>
```

---

## 1. Authentication APIs (`/auth`)

### `POST /auth/register`
Registers a new platform user.

- **Access**: Public
- **Request Body** (`application/json`):
  ```json
  {
    "full_name": "Sarah Jenkins",
    "email": "sarah.jenkins@finguard.org",
    "password": "SecurePassword123!",
    "phone_number": "+91 9876543210",
    "role": "Company",
    "company_id": 1
  }
  ```
- **Response** (`201 Created`):
  ```json
  {
    "status": "success",
    "message": "User registered successfully.",
    "data": {
      "user": {
        "id": 4,
        "company_id": 1,
        "company_name": "FinGuard Enterprise Corp",
        "full_name": "Sarah Jenkins",
        "email": "sarah.jenkins@finguard.org",
        "phone_number": "+91 9876543210",
        "role": "Company",
        "is_active": true,
        "created_at": "2026-07-30T05:12:00+00:00"
      },
      "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    }
  }
  ```

---

### `POST /auth/login`
Authenticates a user and returns a JWT token.

- **Access**: Public
- **Request Body** (`application/json`):
  ```json
  {
    "email": "admin@finguard.com",
    "password": "Password123!"
  }
  ```
- **Response** (`200 OK`):
  ```json
  {
    "status": "success",
    "message": "Login successful.",
    "data": {
      "user": {
        "id": 1,
        "full_name": "System Administrator",
        "email": "admin@finguard.com",
        "role": "Admin"
      },
      "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    }
  }
  ```

---

## 2. Company APIs (`/companies`)

### `GET /companies`
Lists all registered companies.

- **Access**: JWT Required (`Admin`, `Auditor`, `Company`)
- **Response** (`200 OK`):
  ```json
  {
    "status": "success",
    "message": "Companies retrieved successfully.",
    "data": [
      {
        "id": 1,
        "company_name": "FinGuard Enterprise Corp",
        "gst_number": "22AAAAA0000A1Z5",
        "email": "contact@finguard.org",
        "phone_number": "+91 9876543210",
        "address": "100 Tech Park, Silicon Valley, Bengaluru, KA 560100",
        "is_active": true
      }
    ]
  }
  ```

---

### `POST /companies`
Registers a new enterprise company profile.

- **Access**: JWT Required (`Admin`, `Company`)
- **Request Body** (`application/json`):
  ```json
  {
    "company_name": "Apex Global Logistics Pvt Ltd",
    "gst_number": "33BBBCA1111B1Z9",
    "email": "finance@apexglobal.com",
    "phone_number": "+91 9812345678",
    "address": "45 Logistics Hub, Port Road, Chennai, TN 600001"
  }
  ```
- **Response** (`201 Created`):
  ```json
  {
    "status": "success",
    "message": "Company registered successfully.",
    "data": {
      "id": 2,
      "company_name": "Apex Global Logistics Pvt Ltd",
      "gst_number": "33BBBCA1111B1Z9",
      "email": "finance@apexglobal.com"
    }
  }
  ```

---

## 3. Document APIs (`/documents`)

### `POST /documents/upload`
Uploads a financial invoice/receipt document, computes its cryptographic SHA-256 hash, and stores the file metadata.

- **Access**: JWT Required
- **Request Format**: `multipart/form-data`
  - `file`: (Binary document file, e.g. PDF/PNG/JPG)
  - `company_id`: `1` (Integer)
- **Response** (`201 Created`):
  ```json
  {
    "status": "success",
    "message": "Document uploaded and SHA-256 hash generated successfully.",
    "data": {
      "id": 1,
      "company_id": 1,
      "uploaded_by_user_id": 2,
      "file_name": "a1b2c3d4_Vendor_Invoice_001.pdf",
      "original_filename": "Vendor_Invoice_001.pdf",
      "file_type": "application/pdf",
      "file_size": 1048576,
      "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "status": "Pending"
    }
  }
  ```

---

### `GET /documents`
Fetches a list of documents.

- **Access**: JWT Required
- **Query Parameters**:
  - `company_id` (optional): Filter by company ID
  - `status` (optional): Filter by status (`Pending`, `Verified`, `Flagged`, etc.)
- **Response** (`200 OK`):
  ```json
  {
    "status": "success",
    "message": "Documents retrieved successfully.",
    "data": [
      {
        "id": 1,
        "original_filename": "Vendor_Invoice_001.pdf",
        "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "status": "Verified"
      }
    ]
  }
  ```

---

## 4. Notification APIs (`/notifications`)

### `GET /notifications`
Retrieves unread and historical alert notifications for the logged-in user.

- **Access**: JWT Required
- **Response** (`200 OK`):
  ```json
  {
    "status": "success",
    "message": "Notifications retrieved successfully.",
    "data": {
      "notifications": [
        {
          "id": 1,
          "title": "Document Verified",
          "message": "Document inv_2026_001.pdf has been verified and anchored on blockchain.",
          "type": "Info",
          "is_read": true
        }
      ],
      "unread_count": 0
    }
  }
  ```
