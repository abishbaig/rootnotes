import redis

# Initialize Redis client for session management and token storage
# The Redis client is configured to connect to a Redis server running on localhost at the default port 6379, using database 0. The decode_responses=True parameter ensures that Redis responses are returned as strings instead of bytes, which simplifies handling the data in Python.
redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)


if __name__ == "__main__":
    print("Attempting to connect to Redis server...")
    try:
        # Test the connection to the Redis server by sending a ping command. If the server is reachable and responding, it will return True. If there is an issue with the connection (e.g., server not running, incorrect host/port), an exception will be raised, which is caught and logged as an error message.
        if redis_client.ping():
            print("Successfully connected to Redis server.")
    except redis.ConnectionError as e:
        print(f"Error connecting to Redis server: {e}")
