import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def log_query(query, answer):
    logger.info(f"Query: {query} | Answer: {answer}")
