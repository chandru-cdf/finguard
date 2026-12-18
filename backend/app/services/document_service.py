import os
import uuid
from flask import current_app, send_file
from werkzeug.utils import secure_filename
from sqlalchemy import or_
from app import db
from app.models.document import Document
from app.models.company import Company
from app.utils.hashing import calculate_sha256
from app.utils.errors import APIError

class DocumentService:
    """Business service layer for document management and file uploads."""

    ALLOWED_DOCUMENT_CATEGORIES = {
        'Invoice',
        'GST Bills',
        'Financial Statements',
        'Insurance Claim Documents',
        'Other'
    }

    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'webp'}
    MAX_FILE_SIZE_BYTES = 16 * 1024 * 1024  # 16 MB limit

    @staticmethod
    def upload_document(file, company_id: int, user_id: int, document_category: str = 'Financial Statements', title: str = None, description: str = None):
        """Processes multipart file upload, calculates SHA-256 hash, validates file size and type, and saves file & record."""
        if not file or not file.filename:
            raise APIError("No file selected for upload.", status_code=400)

        # Validate Company
        company = Company.query.get(company_id)
        if not company:
            raise APIError(f"Company ID {company_id} does not exist.", status_code=404)

        original_filename = secure_filename(file.filename)
        if not original_filename or original_filename.strip() == '':
            original_filename = 'uploaded_file.pdf'

        # Prevent path traversal attacks
        if '..' in file.filename or '/' in file.filename or '\\' in file.filename:
            # Clean filename strictly
            original_filename = os.path.basename(original_filename)

        file_ext = original_filename.rsplit('.', 1)[-1].lower() if '.' in original_filename else ''
        
        # File type validation
        allowed_exts = current_app.config.get('ALLOWED_EXTENSIONS', DocumentService.ALLOWED_EXTENSIONS)
        if file_ext not in allowed_exts:
            raise APIError(
                f"File type '.{file_ext}' is not supported. Allowed formats: PDF, PNG, JPG, JPEG, WEBP.",
                status_code=400
            )

        # Category validation
        category = document_category if document_category in DocumentService.ALLOWED_DOCUMENT_CATEGORIES else 'Financial Statements'

        # Read binary content to compute SHA-256 & validate size
        file_bytes = file.read()
        file_size = len(file_bytes)

        # File size validation
        max_size = current_app.config.get('MAX_CONTENT_LENGTH', DocumentService.MAX_FILE_SIZE_BYTES)
        if file_size > max_size:
            max_mb = max_size / (1024 * 1024)
            raise APIError(f"File size ({round(file_size / (1024 * 1024), 2)} MB) exceeds maximum allowed limit of {max_mb} MB.", status_code=400)

        if file_size == 0:
            raise APIError("Uploaded file is empty (0 bytes).", status_code=400)

        sha256_hash = calculate_sha256(file_bytes)

        # Check for duplicate document hash
        existing_doc = Document.query.filter_by(sha256_hash=sha256_hash).first()
        if existing_doc:
            raise APIError(
                f"Duplicate Document Detected! A file with identical content already exists (Document #{existing_doc.id}: '{existing_doc.original_filename}').",
                status_code=409,
                errors={'sha256_hash': sha256_hash, 'existing_id': existing_doc.id}
            )

        # Save physical file safely within uploads folder
        unique_filename = f"{uuid.uuid4().hex}_{original_filename}"
        upload_folder = os.path.abspath(current_app.config['UPLOAD_FOLDER'])
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.abspath(os.path.join(upload_folder, unique_filename))

        # Path traversal boundary verification
        if not file_path.startswith(upload_folder):
            raise APIError("Invalid file path / path traversal detected.", status_code=400)

        with open(file_path, "wb") as f:
            f.write(file_bytes)

        # Determine MIME type
        mime_type = file.content_type
        if not mime_type or mime_type == 'application/octet-stream':
            if file_ext == 'pdf':
                mime_type = 'application/pdf'
            elif file_ext in ('jpg', 'jpeg'):
                mime_type = 'image/jpeg'
            elif file_ext == 'png':
                mime_type = 'image/png'
            elif file_ext == 'webp':
                mime_type = 'image/webp'
            else:
                mime_type = f"application/{file_ext}"

        # Save Document ORM Record
        doc = Document(
            company_id=company_id,
            uploaded_by_user_id=user_id,
            file_name=unique_filename,
            original_filename=original_filename,
            title=title if title and title.strip() else original_filename,
            description=description or '',
            document_category=category,
            file_path=file_path,
            file_type=mime_type,
            file_size=file_size,
            sha256_hash=sha256_hash,
            status='Pending'
        )

        db.session.add(doc)
        db.session.commit()

        return doc.to_dict()

    @staticmethod
    def get_documents(company_id=None, status=None, user_id=None, category=None, search=None, file_type=None, page=None, limit=None):
        """Fetches list of documents with optional category, search, status, file type filtering, and pagination."""
        query = Document.query

        if company_id:
            query = query.filter_by(company_id=company_id)
        if user_id:
            query = query.filter_by(uploaded_by_user_id=user_id)
        if status and status.strip():
            query = query.filter_by(status=status.strip())
        if category and category.strip() and category.strip() != 'All':
            query = query.filter(Document.document_category.ilike(f"%{category.strip()}%"))
        if file_type and file_type.strip():
            if file_type.lower() == 'pdf':
                query = query.filter(Document.file_type.ilike('%pdf%'))
            elif file_type.lower() in ('image', 'img'):
                query = query.filter(Document.file_type.ilike('image/%'))

        if search and search.strip():
            s = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    Document.original_filename.ilike(s),
                    Document.title.ilike(s),
                    Document.description.ilike(s),
                    Document.document_category.ilike(s)
                )
            )

        query = query.order_by(Document.created_at.desc())

        # If pagination requested via page parameter
        if page is not None:
            try:
                page = max(1, int(page))
                limit_val = int(limit) if limit and int(limit) > 0 else 20
                limit_val = min(100, limit_val)  # Cap limit at 100 max
            except (ValueError, TypeError):
                page = 1
                limit_val = 20

            total = query.count()
            offset = (page - 1) * limit_val
            docs = query.offset(offset).limit(limit_val).all()
            total_pages = (total + limit_val - 1) // limit_val if limit_val > 0 else 1

            return {
                "page": page,
                "limit": limit_val,
                "total": total,
                "total_pages": total_pages,
                "data": [doc.to_dict() for doc in docs]
            }

        docs = query.all()
        return [doc.to_dict() for doc in docs]

    @staticmethod
    def get_document_by_id(doc_id: int):
        """Retrieves document detail by ID."""
        doc = Document.query.get(doc_id)
        if not doc:
            raise APIError(f"Document ID {doc_id} not found.", status_code=404)
        return doc.to_dict()

    @staticmethod
    def get_document_file(doc_id: int):
        """Streams physical file for inline preview or download."""
        doc = Document.query.get(doc_id)
        if not doc:
            raise APIError(f"Document ID {doc_id} not found.", status_code=404)

        if not os.path.exists(doc.file_path):
            raise APIError(f"Physical file missing on server disk.", status_code=404)

        return send_file(
            doc.file_path,
            mimetype=doc.file_type,
            as_attachment=False,
            download_name=doc.original_filename
        )

    @staticmethod
    def delete_document(doc_id: int):
        """Deletes document record from MySQL database and removes file from disk."""
        doc = Document.query.get(doc_id)
        if not doc:
            raise APIError(f"Document ID {doc_id} not found.", status_code=404)

        # Delete file from disk if present
        if doc.file_path and os.path.exists(doc.file_path):
            try:
                os.remove(doc.file_path)
            except Exception as e:
                current_app.logger.warning(f"Could not remove file {doc.file_path}: {e}")

        # Delete database record
        db.session.delete(doc)
        db.session.commit()
        return True
