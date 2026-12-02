# File: redis_db.py
# Description: Redis database connection
# Author: Prashant Tawde

import os
import redis

redisClient = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True,
)