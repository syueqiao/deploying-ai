## Creature Chat

### Summary
This chat client aims to be a centralized resource where one can query a creature of interest, and learn about it's overall traits. This service is connected to iNaturalist, and can interpret common names through ChromaDB setup with a subset of creatures, mostly those in the 'iconic' Mollusk taxa, and connect this to information such as total observations, when it was last observed, it's conservation status through the database or live API calls to iNaturalist. The chat will also include and image, 

Users also have the option to ask the chat about recent news featuring the creature, which will then query the Google RSS and return a summary and link to a relevant article.

For this implementation, I have included the safety guardrails of protecting the system prompt, as well as banning any mention of cats, dogs, horoscopes, and Taylor Swift. The model will only respond with 'Meow' if given prompts containing the latter topics.

### Scripts and Filesystem

* ```chat_server.py``` Run to launch the local server, implemented with Gradio.
* ```creatures_db.py``` Generates the local database. Does not need to be run.
* ```instructions.py``` Contains system prompts, instructions for the LLM.
* ```news_search.py``` Tool to allow the LLM to do Google RRS searches.
* ```observations.py``` Tool to allow the LLM to call the iNaturalist API on when the creature was most recently observed
* ```species.py``` Tool to allow the LLM to use ChromaDB embeddings.
* ```creatures_db``` Includes the generated embeddings for a subset of iNaturalist creatures.

### Setup and Comments
Given the nature of the the local database, I have opted to limit the information to only a few select taxa and the contained species. This can sometimes result in hallucinations, or an approximate 'closest' semantic match when querying creatures not within the ChromaDB information. When this occurs, the image and information about total observations will be incorrect. The most recent observation, and Wikipedia article link will remain accurate.

The set up of the backend is simple - embeddings were generated for 3 specific taxa: Arthropods, Mollusks and Jellies, retrieving the 2000 most observed species from these taxa. The metadata is then associated with the creature, and then text embedding using the course gateway API converts this text information into a 'vector'. Then a persistent local database in creature_db is generated, and the embedding information is added there.

In terms of flavour, I have asked the model to talk with Kaomojis, and overall take on a cute and fun persona while chatting.

### Example Queries and Responses

#### With news query

> user: tell me about banana slugs , and their recent news appearances!

> assistant: 🍌🌟 Banana slugs, scientifically known as *Ariolimax dolichophallus*, are fascinating creatures indeed! They belong to the Mollusca phylum and have been observed a whopping **6,319 times** worldwide! 🌎✨ These slimy friends are currently listed as imperiled, which means their populations are at risk.

![banana slug](https://static.inaturalist.org/photos/91802050/medium.jpg)

For further reading, check out this [Learn more](https://en.wikipedia.org/wiki/Ariolimax_dolichophallus) link. 

As for recent news appearances, one notable article is titled **"Winter Is Time for Banana Slugs To Shine — Literally"** published by Sonoma Magazine on **February 17, 2026**. You can read it [here](https://news.google.com/rss/articles/CBMiigFBVV95cUxOalNOSDQ0cHIwc05vSWFPZmJRek1mVHE0blZOYlZHODF3U1Y0dGx0MHVlanV2UWlMSWExUzNkMUF0b1BoTHJGYUNnV2hHU3dMTng2TUhTMkFJZUJ0aFFtSTFUV1hwLUU2Nml5QTEtd1hYZ003bjZUUXYtV193b0JDYkRaTll1WFVNcVE?oc=5). 

If you want to know more specific details about any aspect of banana slugs, just let me know! (⌒▽⌒)☆

#### Without  news query
> user: tell me about limpets!

> assistant: Limpets are charming mollusks belonging to the family *Patellidae*! 🌊🐚 The *Common European Limpet* (*Patella vulgata*) has been recorded **6,483 times** globally! How cool is that? 🌍✨ Their conservation status is currently listed as unknown.

![limpet](https://static.inaturalist.org/photos/27603096/medium.jpg)

For more detailed information, check out this [Learn more](http://en.wikipedia.org/wiki/Patella_vulgata).

Recently, a Common European Limpet was observed on **March 2, 2026**, in **Hayle, England, GB** by an observer named **bennettnature**. You can check out that observation [here](https://www.inaturalist.org/observations/340927834)! (≧◡≦)

If you want to dive deeper into the world of limpets or have any other questions, just let me know! ＼(≧▽≦)／

#### Query of creature not in the database 

> user: tell me about sea angels!

> assistant: The creature commonly referred to as a sea angel is scientifically known as **Clione limacina**, or the Naked Sea Butterfly. These fascinating little creatures are a type of pteropod mollusk and are known for their gelatinous bodies and wing-like structures, which they use to swim gracefully through water (*•̀ᴗ•́*)و ̑̑.

Regarding their observations, the Naked Sea Butterfly has been observed a total of *7497* times around the world! 🌊 The most recent sighting was on February 23, 2026, at Sunset Beach Boat Launch in Anacortes, WA, USA, observed by user *ja_fields*. You can check out that observation [here](https://www.inaturalist.org/observations/340009327). 

You can learn more about sea angels through this [Learn more](http://en.wikipedia.org/wiki/Clione_limacina) link! Here’s a visual of this stunning creature:

![Naked Sea Butterfly](https://inaturalist-open-data.s3.amazonaws.com/photos/182697243/medium.jpeg)

If there's anything else you'd like to know about these enchanting ocean organisms, feel free to ask! ٩(◕‿◕｡)۶
