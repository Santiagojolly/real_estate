import re

def normalize_location(location: str) -> str:
    if not location:
        return ""
        
    loc = location.lower()
    
    # Remove common noise words from real estate listings
    noise_phrases = [
        "for sale in", "sale in", "or sale in", "property in", 
        "land in", "apartment in", "commercial in", "under", 
        "within", "located in", "well-located land in",
        "well located land in", "plot in", "house in"
    ]
    
    for phrase in noise_phrases:
        loc = loc.replace(phrase, "")
        
    # Remove extra spaces
    loc = re.sub(r'\s+', ' ', loc).strip()
    
    return loc.title()
