import logging
import json
import gzip
import os
import re

from config.env import path_config

from typing import Generator
from typing import Iterable
from typing import List

# Define module logger
logger = logging.getLogger(__name__)


def _get_book_path(session_name: str, exchange: str) -> str:

    # Define paths
    session_path = os.path.join(path_config.ndjson_data, session_name)
    exchange_path = os.path.join(session_path, exchange.lower())
    book_path = os.path.join(exchange_path, "book")

    return book_path


def _get_book_order_filenames(
    session_name: str, exchange: str, currency_pair: str
) -> Iterable[str]:

    # Enuerate all book files for session
    all_files = os.listdir(_get_book_path(session_name, exchange))

    # Define filename pattern
    book_orders_regex = re.compile(
        f"{currency_pair}-book-orders-(\\d\\d\\d\\d\\d\\d\\d\\d)\\.ndjson\.gz"
    )

    # Define collection of all files mapped by datestrings
    files = {}

    # Iterate through files to find relevant book order files
    for filename in all_files:
        file_match = book_orders_regex.match(filename)
        if file_match:
            datestring = file_match.groups()[0]
            files[datestring] = filename

    # Sort datestrings to retrieve new files in order
    sorted_datestrings = list(files.keys()).sort()
    sorted_files = map(lambda ds: files[ds], sorted_datestrings)

    return sorted_files


def get_book_order_stream(
    session_name: str, exchange: str, currency_pair: str
) -> Generator[dict]:

    # Get sorted relevant filenames
    book_order_filenames = _get_book_order_filenames(
        session_name, exchange, currency_pair
    )

    # Iterate datestrings
    for book_order_filename in book_order_filenames:
        with gzip.open(book_order_filename, "r") as orders_file:
            for line in orders_file:
                yield json.loads(line)


def get_book_snapshot(
    session_name: str, exchange: str, currency_pair: str
) -> List[dict]:

    # Define book path and find snapshot filename with regex
    book_path = _get_book_path(session_name, exchange)

    # Define filename pattern
    book_orders_snapshot_regex = re.compile(
        f"{currency_pair}-book-(\\d\\d\\d\\d\\d\\d\\d\\d-\\d)\\.ndjson\.gz"
    )

    # Find snapshot filename based on pattern
    snapshot_filename = ""
    for filename in os.listdir(book_path):
        book_snapshot_filename_match = book_orders_snapshot_regex.match(filename)
        if book_snapshot_filename_match:
            snapshot_filename = filename
            break

    # Define file and read
    filepath = os.path.join(book_path, snapshot_filename)
    book_file = open(filepath, "r")
    book_snapshot = json.load(book_file)
    book_file.close()

    return book_snapshot
