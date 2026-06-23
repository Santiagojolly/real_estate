from app.llm.llm_router import route_llm

class TitleOptimizerService:
    def optimize_title(self, state: dict, original_title: str, location: str, property_type: str, area: str) -> str:
        prompt = f"""You are a Real Estate Listing Title Optimizer.

Your task is to rewrite property titles to make them professional, informative, and unique while preserving the original meaning.

Rules:
* Keep the property's key information:
  * Location
  * Property type
  * Area/size
  * Major landmarks
  * Key selling points
* Remove spammy words:
  * Best Deal
  * Urgent Sale
  * Hot Property
  * Guaranteed Returns
  * Limited Offer
* Generate a fresh, natural title.
* Do not copy the original title word-for-word.
* Make every title distinct from other listings.
* Length: 8-15 words.
* Return only the new title.

Examples:
Original: "Prime Investment Opportunity Near Kochi Airport"
Rewritten: "10 Cent Residential Plot Close to Kochi Airport in Nedumbassery"

Original: "Urgent Sale Residential Land Near Metro Station"
Rewritten: "Residential Plot Within Walking Distance of Kochi Metro"

Original: "Premium Villa with Modern Amenities in Kakkanad"
Rewritten: "Spacious Family Villa Located in the Heart of Kakkanad"

Original: "Commercial Land Best Deal Near Smart City"
Rewritten: "Commercial Development Land Near SmartCity Kochi Corridor"

Input Data:
Original Title: {original_title}
Location: {location}
Property Type: {property_type}
Area: {area}

Return exactly the rewritten title and nothing else. Do not use quotes around the output.
"""
        response = route_llm(
            prompt=prompt,
            task="property_extraction",
            state=state,
            response_format="text"
        )
        if response:
            return response.strip().strip('"').strip("'")
        return original_title

title_optimizer_service = TitleOptimizerService()
