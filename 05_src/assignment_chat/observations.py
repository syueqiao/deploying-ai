import sys
import os
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from langchain.tools import tool
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from utils.logger import get_logger

_logs = get_logger(__name__)
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.secrets'))

#live service most recent observation
OBS_URL = "https://api.inaturalist.org/v1/observations"

class ObservationData(BaseModel):
    """A single, most recent iNaturalist observation."""
    species: str = Field(..., description="Scientific name of the observed species.")
    common_name: str = Field(..., description="Common name of the species.")
    observed_on: str = Field(..., description="Date the observation was recorded.")
    place: str = Field(..., description="Human-readable location of the observation.")
    observer: str = Field(..., description="iNaturalist username of the observer.")
    observation_url: str = Field(..., description="Link to the full observation on iNaturalist.")

@tool
def recent_observation(species_name: str) -> ObservationData | str:
    """Get the most recent iNaturalist observation for a species by name.
    Use this when the user asks about an organism."""
    response = requests.get(
        OBS_URL,
        params={
            "taxon_name": species_name,
            "order_by": "observed_on",
            "order": "desc",
            "per_page": 1,
        }
    )
    response.raise_for_status()
    results = response.json().get("results", [])

    if not results:
        return f"No observations found for '{species_name}'."

    obs = results[0]
    taxon = obs.get("taxon") or {}
    photos = obs.get("photos") or []

    return ObservationData(
        species=taxon.get("name") or "Unknown",
        common_name=taxon.get("preferred_common_name") or "Unknown",
        observed_on=obs.get("observed_on") or "Unknown",
        place=obs.get("place_guess") or "Unknown location",
        observer=(obs.get("user") or {}).get("login") or "Unknown",
        observation_url=f"https://www.inaturalist.org/observations/{obs.get('id', '')}",
    )
