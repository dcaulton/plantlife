import os
from functools import lru_cache

from neo4j import Driver, GraphDatabase


@lru_cache
def get_neo4j_driver() -> Driver:
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7688")
    user = os.getenv("NEO4J_USER", "plant")
    password = os.getenv("NEO4J_PASSWORD", "the_neo4j_password")
    return GraphDatabase.driver(uri, auth=(user, password))
