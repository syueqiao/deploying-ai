#using an example from the course_chat setup...
import sys
import os

#import stuff

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from langchain.tools import tool
from langchain_openai import OpenAIEmbeddings
from chromadb import EmbeddingFunction
import chromadb
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from utils.logger import get_logger
#update relative path

_logs = get_logger(__name__)
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.secrets'))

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

#change this to be a persistent DB according to requirements
chroma = chromadb.PersistentClient(path=os.path.join(os.path.dirname(__file__), 'creature_db'))
collection = chroma.get_or_create_collection(name="creature_information", 
                                   embedding_function=GatewayEmbeddingFunction()
                                   )

#generate this class that defines the information about each card
class CreatureData(BaseModel):
    """Structured creature data response."""
    name: str = Field(..., description="The scientific and common name(s) of the queried organism.")
    observations: str = Field(..., description="The most recent observation tracked, and total number of observations.")
    creature_overview: str = Field(..., description="Summary of the organism, including information like appearance, conservation status, and habitat locations.")
    photo_url: str = Field(..., description="URL of creature image, from iNaturalist or Wikipedia.")
    wikipedia_url: str = Field(..., description="Link to the Wikipedia article for this species.")

#tool definition
@tool
#int = n essentially outputs n results
def creature_query(query: str, n_results: int = 1) -> list[CreatureData]:
    """Search the iNaturalist database for creatures matching the description in the user query.
    Use this for any questions about creatures."""
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        include=["documents", "metadatas"]
    )

    creature_list = []
    if not results["ids"][0]:
        return creature_list

#check if there are even any results
    for idx in range(len(results["ids"][0])):
        meta = results["metadatas"][0][idx]
        doc = results["documents"][0][idx]

#store in the class that was defined earlier
        creatures_info = CreatureData(
            name=meta.get("name", "Unknown"),
            observations=meta.get("observations", "Unknown"),
            creature_overview=doc,
            photo_url=meta.get("photo_url", "No images :("),
            wikipedia_url=meta.get("wikipedia_url", "Unknown")
        )
        creature_list.append(creatures_info)

    _logs.debug(f"Query '{query}' returned {len(creature_list)} results.")
    return creature_list
