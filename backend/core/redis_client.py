import redis

# Initialize Redis client for session management and token storage
# The Redis client is configured to connect to a Redis server running on localhost at the default port 6379, using database 0. The decode_responses=True parameter ensures that Redis responses are returned as strings instead of bytes, which simplifies handling the data in Python.
redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
