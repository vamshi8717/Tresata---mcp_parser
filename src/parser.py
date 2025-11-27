import argparse
import pandas as pd
import phonenumbers
from phonenumbers import geocoder
import re
import sys
import os

# Import classifier
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from classifier import classify_column, is_phone, is_company, COMPANY_REGEX

def parse_phone_value(value):
    if not isinstance(value, str):
        return None, value
    try:
        # Parse
        # We assume the number might have a country code. If not, we can't guess country easily without default.
        # But the example shows +91, +1, +44.
        z = phonenumbers.parse(value, None)
        if not phonenumbers.is_valid_number(z):
            return None, value
        
        country_name = geocoder.description_for_number(z, "en")
        number = str(z.national_number)
        return country_name, number
    except:
        return None, value

def parse_company_value(value):
    if not isinstance(value, str):
        return value, None
    
    # Find the suffix
    match = COMPANY_REGEX.search(value)
    if match:
        legal = match.group(0)
        # Name is everything before the legal suffix, cleaned up
        # Or maybe the suffix is in the middle? Usually at end.
        # Let's assume we split by the suffix.
        parts = value.split(legal)
        name = parts[0].strip()
        # If name is empty (e.g. "Pvt Ltd" only), that's weird.
        # Also clean up trailing punctuation from name
        name = name.strip(" ,.-&")
        return name, legal
    else:
        return value, None

def process_csv(input_path, output_path="output.csv"):
    try:
        df = pd.read_csv(input_path)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return None

    # Classify columns
    col_types = {}
    col_scores = {} # Store score (fraction of matches) for tie-breaking

    for col in df.columns:
        # We need the score to break ties.
        # Let's reuse the logic from classifier but explicitly get the score here.
        # This is a bit duplicative but safer than changing classifier signature right now.
        
        series = df[col].dropna().astype(str)
        if len(series) == 0:
            col_types[col] = "Other"
            col_scores[col] = 0
            continue
            
        sample = series # Use full series for parsing decision to be accurate, or sample if too big
        if len(sample) > 1000:
            sample = sample.sample(1000, random_state=42)
            
        # Check Phone Score
        phone_score = sample.apply(is_phone).sum() / len(sample)
        
        # Check Company Score
        company_score = sample.apply(is_company).sum() / len(sample)
        
        # Decide type based on max score if above threshold
        # We prioritize Phone > Company > Other for this specific requirement
        best_type = "Other"
        best_score = 0
        
        if phone_score > 0.5: # Threshold
            best_type = "Phone Number"
            best_score = phone_score
        elif company_score > 0.2: # Lower threshold for company
            best_type = "Company Name"
            best_score = company_score
            
        col_types[col] = best_type
        col_scores[col] = best_score

    # Find best Phone column
    phone_cols = [c for c, t in col_types.items() if t == "Phone Number"]
    best_phone_col = None
    if phone_cols:
        best_phone_col = max(phone_cols, key=lambda c: col_scores[c])

    # Find best Company column
    company_cols = [c for c, t in col_types.items() if t == "Company Name"]
    best_company_col = None
    if company_cols:
        best_company_col = max(company_cols, key=lambda c: col_scores[c])

    # Parse
    output_df = pd.DataFrame()
    
    # If we have a phone column, parse it
    if best_phone_col:
        print(f"Detected Phone Column: {best_phone_col}")
        parsed = df[best_phone_col].astype(str).apply(parse_phone_value)
        # parsed is a series of tuples (Country, Number)
        # We want to add them to output
        output_df[best_phone_col] = df[best_phone_col]
        output_df['Country'] = parsed.apply(lambda x: x[0] if x else None)
        output_df['Number'] = parsed.apply(lambda x: x[1] if x else None)
    
    # If we have a company column, parse it
    if best_company_col:
        print(f"Detected Company Column: {best_company_col}")
        parsed = df[best_company_col].astype(str).apply(parse_company_value)
        output_df[best_company_col] = df[best_company_col]
        output_df['Name'] = parsed.apply(lambda x: x[0] if x else None)
        output_df['Legal'] = parsed.apply(lambda x: x[1] if x else None)

    # If neither, just output original? Or empty?
    # The prompt says: "If a file test.csv has both... output.csv with columns: PhoneNumber, Country, Number, CompanyName, Name, Legal"
    # It implies we should keep the original columns too?
    # "Phonenum.csv has PhoneNumber column , then output.csv should be as following... PhoneNumber Country Number"
    # So yes, keep original + new fields.
    
    if output_df.empty:
        print("No Phone or Company columns detected.")
        output_df = df.copy()
        
    output_df.to_csv(output_path, index=False)
    print(f"Output saved to {output_path}")
    return output_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse CSV columns based on semantic type.")
    parser.add_argument("--input", required=True, help="Path to input CSV file")
    parser.add_argument("--output", default="output.csv", help="Path to output CSV file")
    args = parser.parse_args()
    
    process_csv(args.input, args.output)
