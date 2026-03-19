"""
Helper functions for datetime operations with Vietnam timezone (UTC+7)
"""
from datetime import datetime, timezone, timedelta

# Vietnam timezone (UTC+7)
VIETNAM_TZ = timezone(timedelta(hours=7))

def get_vietnam_now():
    """
    Get current datetime in Vietnam timezone (UTC+7)
    Returns: datetime object with Vietnam timezone
    """
    return datetime.now(VIETNAM_TZ)

def get_vietnam_now_str(format='%Y-%m-%d %H:%M:%S'):
    """
    Get current datetime string in Vietnam timezone (UTC+7)
    Args:
        format: strftime format string (default: '%Y-%m-%d %H:%M:%S')
    Returns: formatted datetime string
    """
    return get_vietnam_now().strftime(format)

def get_vietnam_now_iso():
    """
    Get current datetime in ISO format with Vietnam timezone
    Returns: ISO format string
    """
    return get_vietnam_now().isoformat()

def to_vietnam_timezone(dt):
    """
    Convert a datetime object to Vietnam timezone
    Args:
        dt: datetime object (naive or timezone-aware)
    Returns: datetime object with Vietnam timezone
    """
    if dt is None:
        return None
    
    # If datetime is naive, assume it's in Vietnam timezone
    if dt.tzinfo is None:
        return dt.replace(tzinfo=VIETNAM_TZ)
    
    # If datetime has timezone, convert to Vietnam timezone
    return dt.astimezone(VIETNAM_TZ)

def format_vietnam_datetime(dt, format='%Y-%m-%d %H:%M:%S'):
    """
    Format a datetime object to string in Vietnam timezone
    Args:
        dt: datetime object or string
        format: strftime format string
    Returns: formatted datetime string
    """
    if dt is None:
        return None
    
    # If it's a string, try to parse it
    if isinstance(dt, str):
        try:
            # Try common formats
            for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S.%f']:
                try:
                    dt = datetime.strptime(dt, fmt)
                    break
                except ValueError:
                    continue
            else:
                return dt  # Return original string if can't parse
        except:
            return dt
    
    # Convert to Vietnam timezone if needed
    if isinstance(dt, datetime):
        dt = to_vietnam_timezone(dt)
        return dt.strftime(format)
    
    return str(dt)

