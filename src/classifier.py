import pandas as pd
import phonenumbers
import pycountry
from dateutil.parser import parse as date_parse
import re

# Common legal entity suffixes for company detection
COMPANY_SUFFIXES = [
    r'\binc\.?\b', r'\bltd\.?\b', r'\bllc\.?\b', r'\bcorp\.?\b', 
    r'\bgmbh\b', r'\bplc\b', r'\bpvt\b', r'\bs\.a\.\b', r'\bs\.r\.l\.\b',
    r'\bag\b', r'\bkg\b', r'\bco\.?\b', r'\bgroup\b', r'\bholdings\b',
    r'\btechnologies\b', r'\bsystems\b', r'\bsolutions\b', r'\benterprises\b'
]
COMPANY_REGEX = re.compile('|'.join(COMPANY_SUFFIXES), re.IGNORECASE)

def is_phone(value):
    if not isinstance(value, str):
        return False
    try:
        # Heuristic: Phone numbers usually have digits and maybe +, -, (, )
        if not re.search(r'\d', value):
            return False
        # Minimum length check (e.g. 7 digits)
        digits = re.sub(r'\D', '', value)
        if len(digits) < 7:
            return False
            
        # Use phonenumbers to validate
        # We might need a default region, but for international numbers starting with +, it works.
        # If no +, we can try to parse with a common default like 'US' or just check structure.
        # For strict check:
        try:
            z = phonenumbers.parse(value, None)
            return phonenumbers.is_possible_number(z)
        except:
            # Try with a default region if it fails (e.g. US)
            try:
                z = phonenumbers.parse(value, "US")
                return phonenumbers.is_possible_number(z)
            except:
                return False
    except:
        return False

def is_country(value):
    if not isinstance(value, str):
        return False
    try:
        # Check if it's a valid country name or code
        # pycountry lookup
        if pycountry.countries.get(name=value) or \
           pycountry.countries.get(alpha_2=value.upper()) or \
           pycountry.countries.get(alpha_3=value.upper()):
            return True
        # Fuzzy match or common aliases could be added here
        return False
    except:
        return False

def is_company(value):
    if not isinstance(value, str):
        return False
    # Check for legal suffixes
    if COMPANY_REGEX.search(value):
        return True
    return False

def is_date(value):
    if pd.isna(value):
        return False
    try:
        # Use pandas to_datetime which is robust
        pd.to_datetime(value)
        return True
    except:
        return False

def classify_column(series: pd.Series, threshold: float = 0.7) -> str:
    """
    Classifies a pandas Series into one of the semantic types.
    """
    # Drop NAs
    clean_series = series.dropna().astype(str)
    if len(clean_series) == 0:
        return "Other"

    # Sample to speed up if series is large
    sample_size = min(len(clean_series), 100)
    sample = clean_series.sample(n=sample_size, random_state=42)

    # Check Phone
    phone_matches = sample.apply(is_phone).sum()
    if phone_matches / sample_size >= threshold:
        return "Phone Number"

    # Check Country
    country_matches = sample.apply(is_country).sum()
    if country_matches / sample_size >= threshold:
        return "Country"

    # Check Date
    # For date, we can try converting the whole sample
    try:
        pd.to_datetime(sample, errors='raise')
        return "Date"
    except:
        # If strict conversion fails, check count
        date_matches = 0
        for val in sample:
            try:
                pd.to_datetime(val)
                date_matches += 1
            except:
                pass
        if date_matches / sample_size >= threshold:
            return "Date"

    # Check Company
    # Company is harder because names can be anything. 
    # We rely on suffixes. If that fails, we might need to assume 'Other' or use more heuristics.
    # However, the prompt implies we should distinguish it.
    # If it's not the others, and looks like a Title Case string, maybe?
    # Let's stick to suffix regex for high confidence, 
    # but if we have low confidence, we might look at other properties (e.g. avg length, spaces).
    company_matches = sample.apply(is_company).sum()
    if company_matches / sample_size >= 0.3: # Lower threshold for company suffixes as not all have them
        return "Company Name"
    
    # If we are here, it's Other
    return "Other"
