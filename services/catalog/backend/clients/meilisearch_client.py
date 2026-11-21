import os
import meilisearch

client = meilisearch.Client(
    os.environ["MEILI_URL"],
    os.environ["MEILI_API_KEY"],
)