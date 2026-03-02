#using an example from the course_chat setup...
import sys
import os
import requests
from tqdm import tqdm
from langchain_openai import OpenAIEmbeddings
from chromadb import EmbeddingFunction


#import stuff

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv
from utils.logger import get_logger
#update relative path

_logs = get_logger(__name__)

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.secrets'))
chroma = chromadb.PersistentClient(path=os.path.join(os.path.dirname(__file__), "creature_db"))
#set where i wanna go
API_URL = "https://api.inaturalist.org/v1/taxa"
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'species_db')
CREATURES_NUMBER = 200

#issue with direct API
#change embedding access method
class GatewayEmbeddingFunction(EmbeddingFunction):
    def __init__(self):
        self.embedder = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key="any_value",
            base_url="https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
            default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")},
        )

    def __call__(self, input):
        return self.embedder.embed_documents(input)
        
#get some creatures to test
def fetch_creatures(page: int) -> list[dict]:
    response = requests.get(
        API_URL,
        params=[
            ("per_page", 200),
            ("page", page),
            ("rank", "species"),
            ("taxon_id[]", 47120),   # Arthropoda
            ("taxon_id[]", 47115),   # Mollusca
            ("taxon_id[]", 48332),   # Jellies
            ("order_by", "observations_count"),
            ("order", "desc"),
        ]
    )

    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:500]}")  # first 500 chars
    response.raise_for_status()
    return response.json().get("results", [])



#put together the information
def build_document(creature: dict) -> str:
    name = creature.get("name", "Unknown")
    common = creature.get("preferred_common_name") or "Unknown"
    group = creature.get("iconic_taxon_name") or "Unknown"
    status  = creature.get("conservation_status") or "Unknown"
    obs  = creature.get("observations_count") or "Unknown"

    return f"The {common} ({name}) is a {group}. It's current conservation status is: {status}. {name} has been observed {obs} times worldwide."

def build_metadata(creature: dict) -> dict:
    status = creature.get("conservation_status", {})
    return {
        "name": creature.get("name", "Unknown"),
        "common_name": creature.get("preferred_common_name") or "Unknown",
        "taxon_group": creature.get("iconic_taxon_name") or "Unknown",
        "conservation_status": status.get("status_name", "unknown") if status else "Unknown",
        "observations": str(creature.get("observations_count") or "Unknown"),
        "photo_url": creature.get("default_photo", {}).get("medium_url", "") if creature.get("default_photo") else "",
        "wikipedia_url": creature.get("wikipedia_url") or "Unknown"
    }



def setup_collection(collection_name: str = "creature_information"):
    chroma_client = chroma
    collections = chroma_client.list_collections()
    if collection_name in [col.name for col in collections]:
        chroma_client.delete_collection(name=collection_name)

    collection = chroma_client.create_collection(
        name=collection_name,
        embedding_function=GatewayEmbeddingFunction()
        )
    return collection

def load_embeddings_to_db(chroma_inputs, collection, batch_size=1000):
    
    for i in tqdm(range(0, len(chroma_inputs), batch_size)):
        batch = chroma_inputs[i:i + batch_size]
        collection.add(
            documents=[build_document(item) for item in batch],
            metadatas=[build_metadata(item) for item in batch],
            ids=[str(item["id"]) for item in batch]
        )

if __name__ == "__main__":
    collection = setup_collection()
    for page in range(1, 11):
        creatures = fetch_creatures(page)
        load_embeddings_to_db(creatures, collection=collection)
    print("Done!")

