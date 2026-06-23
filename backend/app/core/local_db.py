import sqlite3
import os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "database", "lais_local.db"))

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # properties_extra table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS properties_extra (
        title TEXT PRIMARY KEY,
        source TEXT,
        source_id TEXT,
        listing_url TEXT UNIQUE,
        location_score INTEGER DEFAULT 0,
        metro_distance REAL,
        airport_distance REAL,
        highway_distance REAL,
        it_park_distance REAL,
        hospital_distance REAL,
        school_distance REAL,
        railway_distance REAL,
        market_distance REAL,
        temple_distance REAL,
        mosque_distance REAL,
        church_distance REAL,
        beach_distance REAL,
        port_distance REAL,
        industrial_distance REAL,
        tourist_distance REAL,
        hospital_name TEXT,
        school_name TEXT,
        metro_name TEXT,
        railway_name TEXT,
        market_name TEXT,
        temple_name TEXT,
        mosque_name TEXT,
        church_name TEXT,
        beach_name TEXT,
        port_name TEXT
    )
    """)
    # Migrate existing DB — add any new columns silently
    _new_cols = [
        ("hospital_name",     "TEXT"),
        ("school_name",       "TEXT"),
        ("metro_name",        "TEXT"),
        ("railway_name",      "TEXT"),
        ("market_name",       "TEXT"),
        ("temple_name",       "TEXT"),
        ("mosque_name",       "TEXT"),
        ("church_name",       "TEXT"),
        ("beach_name",        "TEXT"),
        ("port_name",         "TEXT"),
        ("railway_distance",  "REAL"),
        ("market_distance",   "REAL"),
        ("temple_distance",   "REAL"),
        ("mosque_distance",   "REAL"),
        ("church_distance",   "REAL"),
        ("beach_distance",    "REAL"),
        ("port_distance",     "REAL"),
        ("industrial_distance","REAL"),
        ("tourist_distance",  "REAL"),
    ]
    for col, coltype in _new_cols:
        try:
            cursor.execute(f"ALTER TABLE properties_extra ADD COLUMN {col} {coltype}")
        except Exception:
            pass  # column already exists


    # infrastructure_projects_extra table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS infrastructure_projects_extra (
        project_name TEXT PRIMARY KEY,
        source TEXT,
        source_id TEXT,
        completion_date TEXT
    )
    """)

    # news_events table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS news_events (
        id TEXT PRIMARY KEY,
        project_name TEXT,
        location TEXT,
        project_type TEXT,
        impact_score INTEGER,
        source_url TEXT UNIQUE,
        published_at TEXT,
        created_at TEXT
    )
    """)

    # market_trends table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS market_trends (
        location TEXT PRIMARY KEY,
        growth_rate REAL,
        avg_price REAL,
        demand_score INTEGER,
        market_sentiment TEXT,
        updated_at TEXT
    )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_news_location ON news_events(location)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_news_project_type ON news_events(project_type)")

    # llm_cache table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS llm_cache (
        prompt_hash TEXT PRIMARY KEY,
        provider TEXT,
        response TEXT,
        timestamp REAL
    )
    """)
    
    conn.commit()
    conn.close()

# Initialize tables on import
init_db()
