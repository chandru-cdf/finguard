import re

# Regex Patterns
EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
PHONE_REGEX = r'^\+?[0-9]{1,4}?[-. ]?\(?[0-9]{1,3}?\)?[-. ]?[0-9]{3,4}[-. ]?[0-9]{3,4}$'
# Indian GSTIN Format: 2 digits state code, 5 chars PAN, 4 digits PAN, 1 char PAN, 1 entity num, Z, 1 check digit
GST_REGEX = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'

def validate_email(email: str) -> tuple[bool, str | None]:
    """Validates email format."""
    if not email or not isinstance(email, str):
        return False, "Email address is required."
    email = email.strip()
    if not re.match(EMAIL_REGEX, email):
        return False, "Invalid email address format."
    return True, None

def validate_password(password: str) -> tuple[bool, str | None]:
    """
    Validates password strength:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """
    if not password or not isinstance(password, str):
        return False, "Password is required."
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one digit."
    if not re.search(r'[@$!%*?&#^()_+\-=\[\]{};:\'",.<>/\\]', password):
        return False, "Password must contain at least one special character."
    return True, None

def validate_phone_number(phone: str) -> tuple[bool, str | None]:
    """Validates phone number format."""
    if not phone or not isinstance(phone, str):
        return False, "Phone number is required."
    clean_phone = phone.strip()
    if len(clean_phone) < 8 or len(clean_phone) > 20:
        return False, "Phone number must be between 8 and 20 characters."
    if not re.match(PHONE_REGEX, clean_phone):
        return False, "Invalid phone number format."
    return True, None

def validate_gst_number(gstin: str) -> tuple[bool, str | None]:
    """Validates Indian GSTIN 15-character format."""
    if not gstin or not isinstance(gstin, str):
        return False, "GST Number is required."
    clean_gst = gstin.strip().upper()
    if len(clean_gst) != 15:
        return False, "GST Number must be exactly 15 characters long."
    if not re.match(GST_REGEX, clean_gst):
        return False, "Invalid GST Number format (e.g., 22AAAAA0000A1Z5)."
    return True, None

def validate_company_name(name: str) -> tuple[bool, str | None]:
    """Validates company name string."""
    if not name or not isinstance(name, str):
        return False, "Company Name is required."
    clean_name = name.strip()
    if len(clean_name) < 2 or len(clean_name) > 255:
        return False, "Company Name must be between 2 and 255 characters."
    return True, None
