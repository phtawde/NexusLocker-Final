# File: mongo.py
# Description: Configure the Catalog service connection to MongoDB.
# Author: NexusLocker project team (individual author unlisted)

import os
from pymongo import MongoClient


database_name = os.environ["MONGO_DATABASE"]

client = MongoClient(
    host=os.environ["MONGO_HOST"],
    port=int(os.environ.get("MONGO_PORT", "27017")),
    username=os.environ["MONGO_USERNAME"],
    password=os.environ["MONGO_PASSWORD"],
    authSource=database_name,
    serverSelectionTimeoutMS=5000,
)

products = client[database_name]["products"]