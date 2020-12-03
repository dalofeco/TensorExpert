import logging
import json
import gzip
import os
import re
from pathlib import Path
from io import BufferedReader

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
        f"{currency_pair}" + r"-book-orders-(\d\d\d\d\d\d\d\d)\.ndjson\.gz"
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
) -> Generator[dict, None, None]:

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
        f"{currency_pair}" + r"-book-(\d\d\d\d\d\d\d\d-\d{1,2})\.ndjson\.gz"
    )

    # Find snapshot filename based on pattern
    snapshot_filename = ""
    for filename in os.listdir(book_path):
        book_snapshot_filename_match = book_orders_snapshot_regex.match(filename)
        if book_snapshot_filename_match:
            snapshot_filename = filename
            break

    if not snapshot_filename:
        raise FileNotFoundError(
            f"Session {session_name} orderbook snapshot file for ${exchange} {currency_pair} was not found!"
        )

    # Define file and read
    filepath = os.path.join(book_path, snapshot_filename)
    book_snapshot = _read_snapshot(filepath)

    return book_snapshot


def _read_snapshot(filepath: str):
    try:
        with gzip.open(filepath, "r") as book_file:
            with BufferedReader(book_file) as book_file_reader:
                for line in book_file_reader:
                    book_snapshot = json.loads(line)

        return book_snapshot

    except json.JSONDecodeError as ex:
        raise ex

    except gzip.builtins.EOFError as ex:
        logger.info("Unterminated file")
        raise ex


def validate_session_files():

    # Enumerate all sessions
    for session_name in os.listdir(path_config.ndjson_data):

        # Define path to session
        session_path = path_config.ndjson_data / session_name

        # All exchanges
        for exchange in ["coinbase", "binance"]:

            # Define path to exchange folder
            exchange_path = session_path / exchange

            # If exchange folder is present proceed
            if Path.is_dir(exchange_path):

                book_path = exchange_path / "book"
                ticker_path = exchange_path / "ticker"

                if Path.is_dir(book_path):
                    _validate_book_files(book_path)
                if Path.is_dir(ticker_path):
                    _validate_ticker_files(ticker_path)


def _validate_ticker_files(ticker_dir: Path):

    valid_files = 0
    invalid_files = 0

    for ticker_filename in os.listdir(ticker_dir):
        try:
            with gzip.open(ticker_filename, "r") as gzip_file:
                for line in gzip_file:
                    json.loads(line)
            valid_files += 1

        except Exception:
            logger.warning(f"Found invalid file {ticker_filename} in {ticker_dir}")
            invalid_files += 1

    logger.warn(
        f"Found {ticker_dir} has {valid_files} valid and ${invalid_files} invalid files"
    )


def _validate_book_files(book_dir: Path):

    # Define filename pattern
    book_orders_snapshot_regex = re.compile(
        r"\w{3,5}-w{3,5}-book-(\d{8}-\d{1,2})\.ndjson\.gz"
    )

    # Define filename pattern
    book_orders_regex = re.compile(
        r"\w{3,5}-w{3,5}-book-orders-(\d{8}-\d{1,2})\.ndjson\.gz"
    )

    # Keep track
    valid_files = 0
    invalid_files = 0

    # Enumerate directory for book files
    files = os.listdir(book_dir)

    # Validate all files
    for filename in files:
        try:
            if book_orders_regex.match(filename):
                with gzip.open(book_dir / filename) as gzip_file:
                    for line in gzip_file:
                        json.loads(line)

            elif book_orders_snapshot_regex(filename):
                with gzip.open(book_dir / filename) as gzip_file:
                    json.load(gzip_file)

            else:
                return

            valid_files += 1

        except Exception:
            logger.warn(f"Found invalid file {filename} in {book_dir}")
            invalid_files += 1

    logger.info(f"Found {valid_files} valid and {invalid_files} in {book_dir}")
