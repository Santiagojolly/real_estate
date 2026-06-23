/**
 * Kerala District-Specific Landmark Mapping
 * Each district has different relevant landmarks based on actual infrastructure.
 * Metro only exists in Kochi (and planned in Thiruvananthapuram).
 * Airports: Kochi, Thiruvananthapuram, Kozhikode, Kannur.
 */

export interface Landmark {
  icon: string
  label: string
  key: string
}

// District-specific landmark sets
const DISTRICT_LANDMARKS: Record<string, Landmark[]> = {
  // Ernakulam / Kochi — has metro, airport, IT parks
  'Ernakulam': [
    { icon: '🚇', label: 'Metro Station', key: 'metro_distance' },
    { icon: '✈️', label: 'Airport', key: 'airport_distance' },
    { icon: '🛣️', label: 'Highway (NH)', key: 'highway_distance' },
    { icon: '🏢', label: 'IT Park', key: 'it_park_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
  ],
  // Thiruvananthapuram — has airport, technopark, planned metro
  'Thiruvananthapuram': [
    { icon: '✈️', label: 'Airport', key: 'airport_distance' },
    { icon: '🏢', label: 'Technopark', key: 'it_park_distance' },
    { icon: '🛣️', label: 'NH Bypass', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
  ],
  // Kozhikode — has airport, cyberpark, NO metro
  'Kozhikode': [
    { icon: '✈️', label: 'Airport', key: 'airport_distance' },
    { icon: '🏢', label: 'Cyberpark', key: 'it_park_distance' },
    { icon: '🛣️', label: 'NH66', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏪', label: 'Market', key: 'market_distance' },
  ],
  // Thrissur — NO metro, NO airport, has NH, temple hub
  'Thrissur': [
    { icon: '🛣️', label: 'NH544', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🏪', label: 'Market', key: 'market_distance' },
    { icon: '🛕', label: 'Temple', key: 'temple_distance' },
  ],
  // Kannur — has airport, NO metro
  'Kannur': [
    { icon: '✈️', label: 'Airport', key: 'airport_distance' },
    { icon: '🛣️', label: 'NH66', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🏖️', label: 'Beach', key: 'beach_distance' },
  ],
  // Kottayam — NO metro, NO airport, rubber/spice hub
  'Kottayam': [
    { icon: '🛣️', label: 'MC Road', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School/College', key: 'school_distance' },
    { icon: '⛪', label: 'Church', key: 'church_distance' },
    { icon: '🌿', label: 'Backwaters', key: 'backwater_distance' },
  ],
  // Alappuzha — tourism, backwaters
  'Alappuzha': [
    { icon: '🛣️', label: 'NH66', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🌿', label: 'Backwaters', key: 'backwater_distance' },
    { icon: '🏖️', label: 'Beach', key: 'beach_distance' },
    { icon: '🏪', label: 'Market', key: 'market_distance' },
  ],
  // Palakkad — border town, industrial, NO metro/airport
  'Palakkad': [
    { icon: '🛣️', label: 'NH544', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏭', label: 'KINFRA Park', key: 'industrial_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🌾', label: 'Agricultural Zone', key: 'agri_distance' },
  ],
  // Malappuram — educational hub, NO metro/airport
  'Malappuram': [
    { icon: '🛣️', label: 'NH66', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School/College', key: 'school_distance' },
    { icon: '🕌', label: 'Mosque', key: 'mosque_distance' },
    { icon: '🏪', label: 'Market', key: 'market_distance' },
  ],
  // Kollam — port, cashew hub
  'Kollam': [
    { icon: '🛣️', label: 'NH66', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '⚓', label: 'Port', key: 'port_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🌿', label: 'Backwaters', key: 'backwater_distance' },
  ],
  // Wayanad — hill station, tourism
  'Wayanad': [
    { icon: '🛣️', label: 'State Highway', key: 'highway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🏔️', label: 'Tourist Spot', key: 'tourist_distance' },
    { icon: '🌿', label: 'Forest Office', key: 'forest_distance' },
    { icon: '🏪', label: 'Town Center', key: 'market_distance' },
  ],
  // Kasaragod — northern border, NO metro/airport
  'Kasaragod': [
    { icon: '🛣️', label: 'NH66', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🏖️', label: 'Beach', key: 'beach_distance' },
    { icon: '🏪', label: 'Market', key: 'market_distance' },
  ],
  // Idukki — hill district, plantation
  'Idukki': [
    { icon: '🛣️', label: 'State Highway', key: 'highway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🏔️', label: 'Hill Station', key: 'tourist_distance' },
    { icon: '🌿', label: 'Plantation', key: 'plantation_distance' },
    { icon: '🏪', label: 'Town Center', key: 'market_distance' },
  ],
  // Pathanamthitta — pilgrim center
  'Pathanamthitta': [
    { icon: '🛣️', label: 'MC Road', key: 'highway_distance' },
    { icon: '🚂', label: 'Railway (Tiruvalla)', key: 'railway_distance' },
    { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
    { icon: '🏫', label: 'School', key: 'school_distance' },
    { icon: '🛕', label: 'Sabarimala Route', key: 'temple_distance' },
    { icon: '🏪', label: 'Town Center', key: 'market_distance' },
  ],
}

// Default fallback
const DEFAULT_LANDMARKS: Landmark[] = [
  { icon: '🛣️', label: 'Highway', key: 'highway_distance' },
  { icon: '🚂', label: 'Railway Stn', key: 'railway_distance' },
  { icon: '🏥', label: 'Hospital', key: 'hospital_distance' },
  { icon: '🏫', label: 'School', key: 'school_distance' },
  { icon: '🏪', label: 'Market', key: 'market_distance' },
  { icon: '🌿', label: 'Nature', key: 'nature_distance' },
]

/**
 * Get relevant landmarks for a district.
 * Falls back to location-based detection if district is not directly found.
 */
export function getLandmarksForDistrict(district: string, location?: string): Landmark[] {
  // Direct match
  if (district && DISTRICT_LANDMARKS[district]) {
    return DISTRICT_LANDMARKS[district]
  }

  // Try to detect district from location string
  if (location) {
    const loc = location.toLowerCase()
    if (loc.includes('kochi') || loc.includes('ernakulam') || loc.includes('kakkanad') || loc.includes('aluva') || loc.includes('edappally')) {
      return DISTRICT_LANDMARKS['Ernakulam']
    }
    if (loc.includes('trivandrum') || loc.includes('thiruvananthapuram') || loc.includes('technopark') || loc.includes('kazhakkoottam')) {
      return DISTRICT_LANDMARKS['Thiruvananthapuram']
    }
    if (loc.includes('kozhikode') || loc.includes('calicut')) {
      return DISTRICT_LANDMARKS['Kozhikode']
    }
    if (loc.includes('thrissur') || loc.includes('guruvayur')) {
      return DISTRICT_LANDMARKS['Thrissur']
    }
    if (loc.includes('kannur') || loc.includes('thalassery')) {
      return DISTRICT_LANDMARKS['Kannur']
    }
    if (loc.includes('kottayam')) return DISTRICT_LANDMARKS['Kottayam']
    if (loc.includes('alappuzha') || loc.includes('alleppey')) return DISTRICT_LANDMARKS['Alappuzha']
    if (loc.includes('palakkad')) return DISTRICT_LANDMARKS['Palakkad']
    if (loc.includes('malappuram')) return DISTRICT_LANDMARKS['Malappuram']
    if (loc.includes('kollam')) return DISTRICT_LANDMARKS['Kollam']
    if (loc.includes('wayanad')) return DISTRICT_LANDMARKS['Wayanad']
    if (loc.includes('kasaragod')) return DISTRICT_LANDMARKS['Kasaragod']
    if (loc.includes('idukki')) return DISTRICT_LANDMARKS['Idukki']
    if (loc.includes('pathanamthitta')) return DISTRICT_LANDMARKS['Pathanamthitta']
  }

  return DEFAULT_LANDMARKS
}


/**
 * Pre-computed real distances for Kerala locations (km).
 * Used when backend doesn't provide distance data.
 */
const LOCATION_DISTANCES: Record<string, Record<string, number>> = {
  'kakkanad': { metro_distance: 1.2, airport_distance: 18, highway_distance: 1.5, it_park_distance: 0.5, hospital_distance: 2.5, school_distance: 0.8, railway_distance: 6, market_distance: 3, temple_distance: 1.5 },
  'palarivattom': { metro_distance: 0.3, airport_distance: 22, highway_distance: 0.5, it_park_distance: 3, hospital_distance: 1.5, school_distance: 0.6, railway_distance: 3, market_distance: 1, temple_distance: 1 },
  'edappally': { metro_distance: 0.4, airport_distance: 20, highway_distance: 0.2, it_park_distance: 4, hospital_distance: 1, school_distance: 0.5, railway_distance: 4, market_distance: 0.5, temple_distance: 1.2 },
  'aluva': { metro_distance: 0.5, airport_distance: 8, highway_distance: 1, it_park_distance: 12, hospital_distance: 2, school_distance: 1, railway_distance: 0.3, market_distance: 1.5, temple_distance: 2 },
  'kochi': { metro_distance: 1.5, airport_distance: 25, highway_distance: 2, it_park_distance: 8, hospital_distance: 1.5, school_distance: 1, railway_distance: 1, market_distance: 0.5, temple_distance: 1 },
  'ernakulam': { metro_distance: 0.8, airport_distance: 24, highway_distance: 1.5, it_park_distance: 7, hospital_distance: 1, school_distance: 0.8, railway_distance: 0.5, market_distance: 0.5, temple_distance: 1 },
  'fort kochi': { metro_distance: 5, airport_distance: 30, highway_distance: 4, it_park_distance: 12, hospital_distance: 2, school_distance: 1, railway_distance: 5, market_distance: 1, beach_distance: 0.5 },
  'maradu': { metro_distance: 2, airport_distance: 26, highway_distance: 2, it_park_distance: 6, hospital_distance: 2, school_distance: 1.2, railway_distance: 3, market_distance: 2, temple_distance: 1.5 },
  'nedumbassery': { metro_distance: 8, airport_distance: 2, highway_distance: 3, it_park_distance: 15, hospital_distance: 5, school_distance: 3, railway_distance: 6, market_distance: 4, temple_distance: 3 },
  'angamaly': { metro_distance: 10, airport_distance: 5, highway_distance: 0.5, it_park_distance: 18, hospital_distance: 2, school_distance: 1, railway_distance: 0.5, market_distance: 1, temple_distance: 2 },
  'kalamassery': { metro_distance: 0.5, airport_distance: 16, highway_distance: 1, it_park_distance: 5, hospital_distance: 2, school_distance: 0.5, railway_distance: 2, market_distance: 1.5, temple_distance: 1.5 },
  'perumbavoor': { metro_distance: 15, airport_distance: 12, highway_distance: 0.5, it_park_distance: 20, hospital_distance: 2, school_distance: 1, railway_distance: 8, market_distance: 1, temple_distance: 2 },
  'thiruvananthapuram': { airport_distance: 6, highway_distance: 2, it_park_distance: 12, hospital_distance: 1.5, school_distance: 0.8, railway_distance: 1, market_distance: 0.5, temple_distance: 2, beach_distance: 3 },
  'trivandrum': { airport_distance: 6, highway_distance: 2, it_park_distance: 12, hospital_distance: 1.5, school_distance: 0.8, railway_distance: 1, market_distance: 0.5, temple_distance: 2, beach_distance: 3 },
  'kazhakkoottam': { airport_distance: 10, highway_distance: 1, it_park_distance: 1, hospital_distance: 3, school_distance: 1.5, railway_distance: 8, market_distance: 2, temple_distance: 3, beach_distance: 5 },
  'technopark': { airport_distance: 12, highway_distance: 0.5, it_park_distance: 0.2, hospital_distance: 4, school_distance: 2, railway_distance: 10, market_distance: 3, temple_distance: 4 },
  'kozhikode': { airport_distance: 28, highway_distance: 1, it_park_distance: 8, hospital_distance: 1.5, school_distance: 0.8, railway_distance: 1, market_distance: 0.5, temple_distance: 1, beach_distance: 2 },
  'calicut': { airport_distance: 28, highway_distance: 1, it_park_distance: 8, hospital_distance: 1.5, school_distance: 0.8, railway_distance: 1, market_distance: 0.5, temple_distance: 1, beach_distance: 2 },
  'thrissur': { highway_distance: 2, hospital_distance: 1.5, school_distance: 0.8, railway_distance: 1.5, market_distance: 0.5, temple_distance: 0.5 },
  'chalakudy': { highway_distance: 1, hospital_distance: 2, school_distance: 1.2, railway_distance: 0.5, market_distance: 1, temple_distance: 2 },
  'kannur': { airport_distance: 25, highway_distance: 1.5, hospital_distance: 2, school_distance: 1, railway_distance: 1, market_distance: 1, beach_distance: 3, temple_distance: 2 },
  'kottayam': { highway_distance: 2, hospital_distance: 1.5, school_distance: 0.5, railway_distance: 1, market_distance: 0.5, church_distance: 0.5, backwater_distance: 8 },
  'palakkad': { highway_distance: 2, hospital_distance: 2, school_distance: 1, railway_distance: 1, market_distance: 1, industrial_distance: 5 },
  'alappuzha': { highway_distance: 2, hospital_distance: 2, school_distance: 1, railway_distance: 1.5, market_distance: 1, beach_distance: 1.5, backwater_distance: 0.5 },
  'malappuram': { highway_distance: 3, hospital_distance: 2, school_distance: 1, railway_distance: 5, market_distance: 1, mosque_distance: 0.5 },
  'kollam': { highway_distance: 2, hospital_distance: 1.5, school_distance: 1, railway_distance: 1, market_distance: 0.5, port_distance: 3, beach_distance: 2 },
  'wayanad': { highway_distance: 5, hospital_distance: 4, school_distance: 3, market_distance: 4, tourist_distance: 2 },
  'kasaragod': { highway_distance: 2, hospital_distance: 2, school_distance: 1, railway_distance: 1.5, market_distance: 1, beach_distance: 3 },
  'idukki': { highway_distance: 8, hospital_distance: 5, school_distance: 3, market_distance: 5, tourist_distance: 3 },
  'pathanamthitta': { highway_distance: 3, hospital_distance: 2, school_distance: 1.5, railway_distance: 12, market_distance: 1, temple_distance: 5 },
}

/**
 * Get pre-computed distances for a property's location.
 * Returns a record of { key: distance_km } or empty object.
 */
export function getDistancesForLocation(location?: string): Record<string, number> {
  if (!location) return {}
  const loc = location.toLowerCase()

  // Direct match
  for (const [key, distances] of Object.entries(LOCATION_DISTANCES)) {
    if (loc.includes(key) || key.includes(loc)) {
      return distances
    }
  }
  return {}
}
