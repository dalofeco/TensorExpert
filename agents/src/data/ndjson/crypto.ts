/* eslint-disable import/prefer-default-export */
import path from 'path';
import cron from 'node-cron';
import { path_config } from '../../config/env';
import { WinstonModuleLog } from '../../config/winston';
import { CoinbaseBookMessage } from '../../crypto/coinbase/book';
import { PriceTickEntry } from '../../crypto';
import { NdjsonHelper } from './helper';
import { OrderBook } from '../../schema';
import { mkdirp } from '../../utils';
import { getStream, closeManagedStream, closeAllStreams, NdjsonError } from './stream';

const logger = WinstonModuleLog('data.ndjson');

/**
 * Creates a crypto helper to providing option to add price tick to json via stream
 * @param {string} exchange
 * @param {string} currencyPair
 */
export const cryptoNdjson = async (exchange: string): Promise<CryptoNdjsonHelper> => {
  const currentSessionName = () => {
    const sessionNow = new Date();
    const year = sessionNow.getFullYear();
    const month = (sessionNow.getMonth() + 1).toString().padStart(2, '0');
    const day = sessionNow.getDate().toString().padStart(2, '0');
    return `session-${year}${month}${day}`;
  };

  let sessionName: string = '';
  let sessionHome: string;
  let exchangePath: string;
  let tickerPath: string;
  let orderbookPath: string;

  const updateSessionDetails = async () => {
    sessionName = currentSessionName();
    sessionHome = path.join(path_config.ndjson_data, sessionName);
    exchangePath = path.join(sessionHome, exchange);
    tickerPath = path.join(exchangePath, 'ticker');
    orderbookPath = path.join(exchangePath, 'book');

    return mkdirp(sessionHome)
      .then(() => mkdirp(exchangePath))
      .then(() => Promise.all([mkdirp(tickerPath), mkdirp(orderbookPath)]))
      .catch((err) => {
        logger.error(`Failed to create crypto ndjson helper for ${exchange}`, { error: err });
        throw new NdjsonError(`Failed to create crypto ndjson helper for ${exchange}`);
      });
  };

  // Get session details updated
  await updateSessionDetails();

  // Schedule session name daily update
  const sessionNameTask = cron.schedule('0,0,0,*,*,*', updateSessionDetails);

  return {
    name: sessionName,
    addTickerEntry: (tick: PriceTickEntry, currencyPair: string) => {
      const filename = `${currencyPair}.ndjson`;
      const filepath = path.join(tickerPath, filename);
      const managedStream = getStream(filepath);
      managedStream.stream.write(tick, (err) => {
        if (err) logger.error(err);
      });
    },
    addOrderBookSnapshot: (orderBook: OrderBook, currencyPair: string) => {
      const filename = `${currencyPair}-book.ndjson`;
      const filepath = path.join(orderbookPath, filename);
      const managedStream = getStream(filepath);
      managedStream.stream.write(orderBook, (err) => {
        if (err) logger.error(err);
        else closeManagedStream(filename);
      });
    },
    addOrderMessage: (orderMsg: CoinbaseBookMessage, currencyPair: string) => {
      const filename = `${currencyPair}-orders.ndjson`;
      const filepath = path.join(orderbookPath, filename);
      const managedStream = getStream(filepath);
      managedStream.stream.write(orderMsg, (err) => {
        if (err) logger.error(err);
      });
    },
    close: () => {
      sessionNameTask.stop();
      return closeAllStreams();
    },
  };
};

interface CryptoNdjsonHelper extends NdjsonHelper {
  name: string;
  addTickerEntry: (priceTick: PriceTickEntry, currencyPair: string) => void;
  addOrderMessage: (orderMsg: CoinbaseBookMessage, currencyPair: string) => void;
  addOrderBookSnapshot: (orderBook: OrderBook, currencyPair: string) => void;
  close: () => Promise<PromiseSettledResult<void>[]>;
}

export default cryptoNdjson;
