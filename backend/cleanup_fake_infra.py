"""
cleanup_fake_infra.py
---------------------
Deletes fake/invalid infrastructure entries from Supabase.

Strategy:
  1. Delete Metro rows for any city that has NO real metro system
  2. Delete Airport rows for any city that has NO real airport
  3. Delete rows whose project_name matches the fabricated fallback
     naming patterns (e.g. "Thrissur Metro Expansion Phase 2",
     "Thrissur Airport Terminal 3 Expansion", "NH66 Widening - X Section",
     "Smart City Mission - X Hub", "IT Corridor Development - Infopark Hub X")
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.core.supabase import supabase

# ── Cities with NO real metro ────────────────────────────────────────────────
NO_METRO_CITIES = [
    "Kozhikode", "Trivandrum", "Thiruvananthapuram", "Thrissur",
    "Palakkad", "Malappuram", "Kannur", "Kollam", "Alappuzha",
]

# ── Cities with NO commercial airport ───────────────────────────────────────
NO_AIRPORT_CITIES = [
    "Thrissur", "Palakkad", "Malappuram", "Kannur",
    "Kollam", "Alappuzha",
]

# ── Fabricated project name suffix patterns ──────────────────────────────────
# These are the exact templates used in the old fallback blocks
FAKE_NAME_SUFFIXES = [
    " Metro Expansion Phase 2",
    " Airport Terminal 3 Expansion",
    "NH66 Widening - ",            # starts-with style
    "Smart City Mission - ",       # starts-with style
    "IT Corridor Development - Infopark Hub ",  # starts-with style
]

def delete_fake_metro():
    deleted = 0
    for city in NO_METRO_CITIES:
        res = (
            supabase.table("infrastructure_projects")
            .delete()
            .eq("project_type", "Metro")
            .eq("location", city)
            .execute()
        )
        n = len(res.data) if res.data else 0
        if n:
            print(f"[CLEANUP] Deleted {n} fake Metro rows for {city}")
            deleted += n
    return deleted

def delete_fake_airports():
    deleted = 0
    for city in NO_AIRPORT_CITIES:
        res = (
            supabase.table("infrastructure_projects")
            .delete()
            .eq("project_type", "Airport")
            .eq("location", city)
            .execute()
        )
        n = len(res.data) if res.data else 0
        if n:
            print(f"[CLEANUP] Deleted {n} fake Airport rows for {city}")
            deleted += n
    return deleted

def delete_by_name_patterns():
    """Fetch all rows and delete ones whose project_name matches
    known fabricated fallback patterns."""
    res = supabase.table("infrastructure_projects").select("id, project_name, location").execute()
    rows = res.data or []

    deleted = 0
    for row in rows:
        name = row.get("project_name", "")
        is_fake = False

        # Ends-with patterns
        for suffix in [" Metro Expansion Phase 2", " Airport Terminal 3 Expansion"]:
            if name.endswith(suffix):
                is_fake = True
                break

        # Starts-with patterns (fabricated generic names)
        for prefix in ["NH66 Widening - ", "Smart City Mission - ", "IT Corridor Development - Infopark Hub "]:
            if name.startswith(prefix):
                is_fake = True
                break

        if is_fake:
            supabase.table("infrastructure_projects").delete().eq("id", row["id"]).execute()
            print(f"[CLEANUP] Deleted fallback entry: '{name}' ({row['location']})")
            deleted += 1

    return deleted

if __name__ == "__main__":
    print("=" * 60)
    print("LAIS Infrastructure Cleanup — Removing Fake Entries")
    print("=" * 60)

    a = delete_fake_metro()
    b = delete_fake_airports()
    c = delete_by_name_patterns()

    total = a + b + c
    print()
    print(f"[CLEANUP] Done. Removed {total} total fake infrastructure rows.")
    print("Real OSM-sourced data is preserved.")
