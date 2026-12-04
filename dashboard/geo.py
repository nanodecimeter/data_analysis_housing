"""Reference geography for the dashboard.

The Tenancy Services extracts contain no coordinates and no TLA -> region
link, so both are supplied here as *reference data* (not statistics).
The TLA mapping is validated against the region dataset in
tests/test_dashboard_analysis.py (bond totals must reconcile).
"""
import pandas as pd

TLA_TO_REGION = {
    # Northland
    "Far North District": "Northland Region",
    "Whangarei District": "Northland Region",
    "Kaipara District": "Northland Region",
    # Auckland
    "Auckland": "Auckland Region",
    # Waikato
    "Thames-Coromandel District": "Waikato Region",
    "Hauraki District": "Waikato Region",
    "Waikato District": "Waikato Region",
    "Matamata-Piako District": "Waikato Region",
    "Hamilton City": "Waikato Region",
    "Waipa District": "Waikato Region",
    "Otorohanga District": "Waikato Region",
    "South Waikato District": "Waikato Region",
    "Waitomo District": "Waikato Region",
    "Taupo District": "Waikato Region",
    # Bay of Plenty
    "Western Bay of Plenty District": "Bay of Plenty Region",
    "Tauranga City": "Bay of Plenty Region",
    "Rotorua District": "Bay of Plenty Region",
    "Whakatane District": "Bay of Plenty Region",
    "Kawerau District": "Bay of Plenty Region",
    "Opotiki District": "Bay of Plenty Region",
    # Gisborne
    "Gisborne District": "Gisborne Region",
    # Hawke's Bay
    "Wairoa District": "Hawke's Bay Region",
    "Hastings District": "Hawke's Bay Region",
    "Napier City": "Hawke's Bay Region",
    "Central Hawke's Bay District": "Hawke's Bay Region",
    # Taranaki
    "New Plymouth District": "Taranaki Region",
    "Stratford District": "Taranaki Region",
    "South Taranaki District": "Taranaki Region",
    # Manawatu-Wanganui
    "Ruapehu District": "Manawatu-Wanganui Region",
    "Whanganui District": "Manawatu-Wanganui Region",
    "Rangitikei District": "Manawatu-Wanganui Region",
    "Manawatu District": "Manawatu-Wanganui Region",
    "Palmerston North City": "Manawatu-Wanganui Region",
    "Tararua District": "Manawatu-Wanganui Region",
    "Horowhenua District": "Manawatu-Wanganui Region",
    # Wellington
    "Kapiti Coast District": "Wellington Region",
    "Porirua City": "Wellington Region",
    "Upper Hutt City": "Wellington Region",
    "Lower Hutt City": "Wellington Region",
    "Wellington City": "Wellington Region",
    "Masterton District": "Wellington Region",
    "Carterton District": "Wellington Region",
    "South Wairarapa District": "Wellington Region",
    # Top of the South
    "Tasman District": "Tasman Region",
    "Nelson City": "Nelson Region",
    "Marlborough District": "Marlborough Region",
    # West Coast
    "Buller District": "West Coast Region",
    "Grey District": "West Coast Region",
    "Westland District": "West Coast Region",
    # Canterbury
    "Kaikoura District": "Canterbury Region",
    "Hurunui District": "Canterbury Region",
    "Waimakariri District": "Canterbury Region",
    "Christchurch City": "Canterbury Region",
    "Selwyn District": "Canterbury Region",
    "Ashburton District": "Canterbury Region",
    "Timaru District": "Canterbury Region",
    "Mackenzie District": "Canterbury Region",
    "Waimate District": "Canterbury Region",
    # Otago
    "Waitaki District": "Otago Region",  # straddles Canterbury/Otago; see tests
    "Central Otago District": "Otago Region",
    "Queenstown-Lakes District": "Otago Region",
    "Dunedin City": "Otago Region",
    "Clutha District": "Otago Region",
    # Southland
    "Southland District": "Southland Region",
    "Gore District": "Southland Region",
    "Invercargill City": "Southland Region",
}

# Approximate region centroids (lat, lon) used ONLY to place map bubbles.
REGION_COORDS = {
    "Northland Region": (-35.55, 173.95),
    "Auckland Region": (-36.85, 174.76),
    "Waikato Region": (-37.85, 175.30),
    "Bay of Plenty Region": (-37.90, 176.90),
    "Gisborne Region": (-38.55, 177.90),
    "Hawke's Bay Region": (-39.50, 176.85),
    "Taranaki Region": (-39.30, 174.10),
    "Manawatu-Wanganui Region": (-39.90, 175.60),
    "Wellington Region": (-41.05, 175.40),
    "Tasman Region": (-41.55, 172.50),
    "Nelson Region": (-41.28, 173.28),
    "Marlborough Region": (-41.60, 173.80),
    "West Coast Region": (-42.80, 171.20),
    "Canterbury Region": (-43.50, 171.70),
    "Otago Region": (-45.30, 169.80),
    "Southland Region": (-45.90, 168.00),
}

UNASSIGNED = "Unassigned"


def attach_parent_region(df: pd.DataFrame, level: str) -> pd.DataFrame:
    """Add a `region` column. Regions map to themselves; TLAs via TLA_TO_REGION."""
    df = df.copy()
    loc = df["location"].astype(str)
    if level == "Region":
        df["region"] = loc
    else:
        df["region"] = loc.map(TLA_TO_REGION).fillna(UNASSIGNED)
        df.loc[loc.isin(["ALL", "NA"]), "region"] = loc
    return df
