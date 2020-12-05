/* eslint-disable import/prefer-default-export */
import path from 'path';
import { path_config } from '../../config/env';
import { WinstonModuleLog } from '../../config/winston';
import { CoinbaseBookMessage } from '../../crypto/coinbase/book';
import { PriceTickEntry } from '../../crypto';
import { NdjsonHelper } from './helper';
import { OrderBook } from '../../schema';
import { getStream, closeManagedStream, closeTaggedStreams } from './stream';

const logger = WinstonModuleLog('data.ndjson');

/**
 * Creates a crypto helper to providing option to add price tick to json via stream
 * @param {string} exchange
 */
const cryptoNdjson = async (exchange: string): Promise<CryptoNdjsonHelper> => {
  /**
   * Get current session name based on datestring
   * @param {string} datestring
   * @returns {string} session name
   */
  const getCurrentSessionName = (date: Date): string => {
    const year = date.getFullYear();
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const day = date.getDate().toString().padStart(2, '0');
    return `session-${year}${month}${day}`;
  };

  /**
   * Get exchange path relevant to datestring
   * @param {string} datestring
   * @returns {string}
   */
  const getExchangePath = (date: Date): string => {
    const sessionName = getCurrentSessionName(date);
    const sessionHome = path.join(path_config.ndjson_data, sessionName);
    return path.join(sessionHome, exchange);
  };

  /**
   * Get exchange path relevant to datestring
   * @param {string} datestring
   * @returns {string}
   */
  const getTickerPath = (date: Date) => {
    const exchangePath = getExchangePath(date);
    return path.join(exchangePath, 'ticker');
  };

  /**
   * Get exchange path relevant to datestring
   * @param {string} datestring
   * @returns {string}
   */
  const getOrderBookPath = (date: Date) => {
    const exchangePath = getExchangePath(date || new Date());
    return path.join(exchangePath, 'book');
  };

  /**
   * Add a ticker entry for a tick
   * @param {PriceTickEntry} tick
   * @param {string} currencyPair
   */
  const addTickerEntry = async (tick: PriceTickEntry, currencyPair: string) => {
    const tickerPath = getTickerPath(new Date(tick.time));
    const filename = `${currencyPair}.ndjson`;
    const filepath = path.join(tickerPath, filename);
    const managedStream = await getStream(filepath, exchange);
    managedStream.stream.write(tick, (err) => {
      if (err) logger.error(err);
    });
  };

  /**
   * Add an order book snapshot
   * @param {OrderBook} orderBook
   * @param {string} currencyPair
   */
  const addOrderBookSnapshot = async (orderBook: OrderBook, currencyPair: string) => {
    const orderBookPath = getOrderBookPath(new Date(orderBook.time));
    const filename = `${currencyPair}-book.ndjson`;
    const filepath = path.join(orderBookPath, filename);
    const managedStream = await getStream(filepath, exchange);
    managedStream.stream.write(orderBook, async (err) => {
      if (err) logger.error(err);
      else await closeManagedStream(filename, exchange);
    });
  };

  /**
   * Add an order book message
   * @param {CoinbaseBookMessage} orderMsg
   * @param {string} currencyPair
   */
  const addOrderMessage = async (orderMsg: CoinbaseBookMessage, currencyPair: string) => {
    const orderBookPath = getOrderBookPath(new Date(orderMsg.time));
    const filename = `${currencyPair}-orders.ndjson`;
    const filepath = path.join(orderBookPath, filename);
    const managedStream = await getStream(filepath, exchange);
    managedStream.stream.write(orderMsg, (err) => {
      if (err) logger.error(err);
    });
  };

  /**
   * Close the crypto ndjson stream
   */
  const close = () => {
    return closeTaggedStreams(exchange);
  };

  return {
    addTickerEntry,
    addOrderBookSnapshot,
    addOrderMessage,
    close,
  };
};

interface CryptoNdjsonHelper extends NdjsonHelper {
  addTickerEntry: (priceTick: PriceTickEntry, currencyPair: string) => Promise<void>;
  addOrderMessage: (orderMsg: CoinbaseBookMessage, currencyPair: string) => Promise<void>;
  addOrderBookSnapshot: (orderBook: OrderBook, currencyPair: string) => Promise<void>;
  close: () => Promise<void>;
}

export default cryptoNdjson;
