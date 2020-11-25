import asyncio
import schedule
import datetime
import calendar
import time

from constants.crypto import Exchanges
from data.hdf5.dataset import create_dataset_from_influxdb
from data.influxdb.crypto import CryptoInfluxDBHelper


def _daily_hdf5_ingest():

    # Get current date
    date = datetime.datetime.now()
    date_string = date.strftime("%Y%m%d")

    # Get to and from date time
    from_date = datetime.datetime(date.year, date.month, date.day, 0, 0, 0, 0)
    to_date = datetime.datetime(date.year, date.month, date.day, 23, 59, 59, 999)

    # Define target name
    name = f"agent-{date_string}"

    # Define async functionality under single function
    async def _daily_hdf5_ingest_async():

        # Get all exchanges
        exchanges = Exchanges.keys()
        for exchange in exchanges:

            # Connect via influx helper to database
            influx_helper = CryptoInfluxDBHelper(exchange)
            currency_pairs = influx_helper.get_currency_pairs()

            for currency_pair in currency_pairs:
                await create_dataset_from_influxdb(
                    name,
                    exchange,
                    currency_pair,
                    from_date.timestamp(),
                    to_date.timestamp(),
                )

    # Run async task
    ingest_task = asyncio.create_task(_daily_hdf5_ingest_async)
    asyncio.ensure_future(ingest_task)


# Daily check for new month
def _daily_month_hdf5_check():

    # Get current date
    date = datetime.datetime.now()

    # On the first of each month
    if date.day == 1:

        # Run the monthly ingest
        _monthly_hdf5_ingest()


# Monthly ingest into single hdf5 file for each (exchange, currency pair) set
def _monthly_hdf5_ingest():

    # Get current date
    date = datetime.datetime.now()
    date_string = date.strftime("%Y%m")

    # Get to and from date time
    from_date = datetime.datetime(date.year, date.month, 1, 0, 0, 0, 0)
    last_day_of_month = calendar.monthrange(date.year, date.month)[1]
    to_date = datetime.datetime(
        date.year, date.month, last_day_of_month, 23, 59, 59, 999
    )

    # Define target name
    name = f"agent-{date_string}"

    # Define async functionality under single function
    async def _monthly_hdf5_ingest_async():

        # Get all exchanges
        exchanges = Exchanges.keys()
        for exchange in exchanges:

            # Connect via influx helper to database
            influx_helper = CryptoInfluxDBHelper(exchange)
            currency_pairs = influx_helper.get_currency_pairs()

            for currency_pair in currency_pairs:
                await create_dataset_from_influxdb(
                    name,
                    exchange,
                    currency_pair,
                    from_date.timestamp(),
                    to_date.timestamp(),
                )

    # Run async task
    ingest_task = asyncio.create_task(_monthly_hdf5_ingest_async)
    asyncio.ensure_future(ingest_task)


def monitor_influxdb_agents():

    # Schedule daily ingest
    schedule.every().day.at("00:00").do(_daily_hdf5_ingest)

    # Schedule monthly ingest
    schedule.every().day.at("00:00").do(_daily_month_hdf5_check)

    # Run endlessly
    while True:
        schedule.run_pending()
        time.sleep(1)
