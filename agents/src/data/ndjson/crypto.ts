/* eslint-disable import/prefer-default-export */
import path from 'path';
import { CoinbaseBookMessage } from '../../crypto/coinbase/book';
import { PriceTickEntry } from '../../crypto';
import { NdjsonHelper } from './helper';
import { OrderBook } from '../../schema';
import { mkdir, mkdirp } from '../../utils';
import { WinstonModuleLog } from '../../config/winston';
import { getStream, closeManagedStream, closeAllStreams, NdjsonError } from './stream';
import { path_config } from '../../config/env';

const logger = WinstonModuleLog('data.ndjson');

/**
 * Creates a crypto helper to providing option to add price tick to json via stream
 * @param {string} exchange
 * @param {string} currencyPair
 */
export const cryptoNdjson = (exchange: string): Promise<CryptoNdjsonHelper> => {
  const sessionNow = new Date();
  const sessionDatestring =
    `${sessionNow.getFullYear()}${sessionNow.getMonth()}${sessionNow.getDate()}` +
    `${sessionNow.getHours()}${sessionNow.getMinutes()}`;

  const sessionHome = `session-${sessionDatestring}`;
  const exchangeHome = path.join(sessionHome, exchange);
  const tickerHome = path.join(exchangeHome, 'ticker');
  const orderBookHome = path.join(exchangeHome, 'book');

  return mkdirp(path.join(path_config.ndjson_data, sessionHome))
    .then(() => mkdir(path.join(path_config.ndjson_data, exchangeHome)))
    .then(() =>
      Promise.all([
        mkdir(path.join(path_config.ndjson_data, tickerHome)),
        mkdir(path.join(path_config.ndjson_data, orderBookHome)),
      ]),
    )
    .then(() => ({
      addTickerEntry: (tick: PriceTickEntry, currencyPair: string) => {
        const now = new Date(tick.time);
        const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
        const filename = `${currencyPair}-${datestring}.ndjson.gz`;
        const filepath = path.join(tickerHome, filename);
        const managedStream = getStream(filepath);
        managedStream.stream.write(tick, (err) => {
          if (err) logger.error(err);
        });
      },
      addOrderBookSnapshot: (orderBook: OrderBook, currencyPair: string) => {
        const now = new Date();
        const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}-${now.getHours()}`;
        const filename = `${currencyPair}-book-${datestring}.ndjson.gz`;
        const filepath = path.join(orderBookHome, filename);
        const managedStream = getStream(filepath);
        managedStream.stream.write(orderBook, (err) => {
          if (err) logger.error(err);
          else closeManagedStream(filename);
        });
      },
      addOrderMessage: (orderMsg: CoinbaseBookMessage, currencyPair: string) => {
        const now = new Date(orderMsg.time);
        const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
        const filename = `${currencyPair}-book-orders-${datestring}.ndjson.gz`;
        const filepath = path.join(orderBookHome, filename);
        const managedStream = getStream(filepath);
        managedStream.stream.write(orderMsg, (err) => {
          if (err) logger.error(err);
        });
      },
      close: closeAllStreams,
    }))
    .catch((err) => {
      logger.error(`Failed to create crypto ndjson helper for ${exchange}`, { error: err });
      throw new NdjsonError(`Failed to create crypto ndjson helper for ${exchange}`);
    });
};

interface CryptoNdjsonHelper extends NdjsonHelper {
  addTickerEntry: (priceTick: PriceTickEntry, currencyPair: string) => void;
  addOrderMessage: (orderMsg: CoinbaseBookMessage, currencyPair: string) => void;
  addOrderBookSnapshot: (orderBook: OrderBook, currencyPair: string) => void;
}

export default cryptoNdjson;
