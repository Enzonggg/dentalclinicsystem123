from datetime import datetime

def parse_date_safely(date_value):
    """
    Safely parse a date value that could be a string or datetime object
    Returns a datetime object or None if parsing fails
    """
    if isinstance(date_value, datetime):
        return date_value
    
    if not date_value:
        return None
        
    if isinstance(date_value, str):
        # Try various date formats
        formats = [
            '%Y-%m-%d %H:%M:%S',  # 2025-04-27 14:30:00
            '%Y-%m-%d %H:%M',     # 2025-04-27 14:30
            '%Y-%m-%d',           # 2025-04-27
            '%d/%m/%Y %H:%M:%S',  # 27/04/2025 14:30:00
            '%d/%m/%Y %H:%M',     # 27/04/2025 14:30
            '%d/%m/%Y',           # 27/04/2025
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_value, fmt)
            except ValueError:
                continue
                
    return None

def is_date_after(date1, date2):
    """
    Safely compare two dates that could be strings or datetime objects
    Returns True if date1 is after date2, False otherwise
    """
    date1_obj = parse_date_safely(date1)
    date2_obj = parse_date_safely(date2)
    
    if date1_obj is None or date2_obj is None:
        return False
        
    return date1_obj > date2_obj
