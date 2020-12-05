import { ApiError } from '../../api/error';
import logger from '../../config/winston';
// import { WinstonModuleLog } from '../../config/winston';
import { DataError } from '../../error';
import { OrderBook } from '../../schema';
import CoinbaseAxios from './axios';
import { CoinbaseEndpoints } from './config';

export const a = 1;

// const logger = WinstonModuleLog('crypto.coinbase.book');
// const orderBooks: OrderBooks = {};

/**
 * Get a snapshot from Coinbase API of order book
 * @param {string} currencyPair  currency pair to get snapshot for
 * @returns {OrderBook}
 * @throws {ApiError}
 */
export const getOrderBook = (currencyPair: string): Promise<OrderBook> => {
  // Define order book level
  // Order book levels are
  //   1	- Only the best bid and ask
  //   2	- Top 50 bids and asks (aggregated)
  //   3	- Full order book (non aggregated)
  const level = 3;

  // Request from Coinbase API order book endpoint
  return CoinbaseAxios.get(CoinbaseEndpoints.orderBook(currencyPair), { params: { level } })
    .then((res) => {
      if (res.status !== 200) throw new ApiError(`Recieved ${res.status} code fetching ${currencyPair} order book`);
      return res.data;
    })
    .then((book: Partial<CoinbaseRawOrderBook>) => {
      // Semi-validate book object
      if (!book.bids || !book.asks || !book.sequence)
        throw new ApiError(`Failed to get valid order book snapshot${book ? `: keys=${Object.keys(book)}` : ''}`);
      // Process asks
      const asks: OrderBook['asks'] = book.asks.map((ask) => ({
        price: parseFloat(ask[0]),
        size: parseFloat(ask[1]),
        id: ask[2],
      }));

      // Process bids
      const bids: OrderBook['bids'] = book.bids.map((bid) => ({
        price: parseFloat(bid[0]),
        size: parseFloat(bid[1]),
        id: bid[2],
      }));

      // Get sequence number
      const sequence = parseInt(book.sequence, 10);

      return {
        time: Date.now(),
        sequence,
        bids,
        asks,
      };
    })
    .catch((err) => {
      if (err) logger.error(`An error ocurred fetching ${currencyPair} orderbook`, { error: err });
      throw new ApiError(`An error ocurred fetching ${currencyPair} orderbook`);
    });
};

// Define constants for message types
export const CoinbaseBookMessageTypes = {
  received: 'received',
  open: 'open',
  done: 'done',
  match: 'match',
  change: 'change',
  stop: 'stop',
};

// Define constants for order types
export const CoinbaseBookMessageOrderTypes = {
  limit: 'limit',
  market: 'market',
};

/**
 * Validates an incoming order message
 * @param {any} orderMsg
 * @returns {CoinbaseBookMessage}
 * @throws {DataError}
 */
export const parseBookMessage = (msg: any): [GenericCoinbaseBookMessage, string] => {
  // const mandatoryOrderFields = ['type', 'time', 'product_id', 'sequence', 'order_id', 'size', 'price', 'order_type'];
  // if (!mandatoryOrderFields.every((key) => Object.keys(msg).includes(key)))
  //   throw new DataError(`Missing mandatory fields from order message! Got :${Object.keys(msg)}`);

  const currencyPair = msg.product_id;

  // Parse generic entries
  const genericBookMessage: GenericCoinbaseBookMessage = {
    type: `${msg.type}` as CoinbaseBookMessage['type'],
    sequence: parseInt(msg.sequence, 10),
    time: Date.parse(msg.time),
    price: parseFloat(msg.price),
    order_id: `${msg.order_id}`,
    side: msg.side === 'sell' ? 'sell' : 'buy',
  };

  // More specifically parse book message
  const bookMessage = (() => {
    switch (msg.type) {
      case CoinbaseBookMessageTypes.received:
        return {
          ...genericBookMessage,
          size: parseFloat(msg.size),
          order_type: `${msg.order_type}`,
        } as CoinbaseRecievedBookMessage;

      case CoinbaseBookMessageTypes.open:
        return {
          ...genericBookMessage,
          remaining_size: parseFloat(msg.remaining_size),
        } as CoinbaseOpenBookMessage;

      case CoinbaseBookMessageTypes.done:
        return {
          ...genericBookMessage,
          reason: `${msg.reason}`,
          remaining_size: parseFloat(msg.remaining_size),
        } as CoinbaseDoneBookMessage;

      case CoinbaseBookMessageTypes.match:
        return {
          ...genericBookMessage,
          maker_order_id: `${msg.maker_order_id}`,
          taker_order_id: `${msg.taker_order_id}`,
          size: parseFloat(msg.size),
        } as CoinbaseMatchBookMessage;

      case CoinbaseBookMessageTypes.change:
        return {
          ...genericBookMessage,
          new_size: msg.new_size !== undefined ? parseFloat(msg.new_size) : undefined,
          old_size: msg.new_size !== undefined ? parseFloat(msg.old_size) : undefined,
          new_funds: msg.new_size !== undefined ? parseFloat(msg.new_funds) : undefined,
          old_funds: msg.new_size !== undefined ? parseFloat(msg.old_funds) : undefined,
        } as CoinbaseChangeBookMessage;

      case CoinbaseBookMessageTypes.stop:
        return {
          ...genericBookMessage,
        } as CoinbaseStopBookMessage;

      default:
        throw new DataError(`Unrecognized book message type: ${msg.type}`);
    }
  })();

  return [bookMessage, currencyPair];
};

// interface OrderBooks {
//   [key: string]: OrderBook;
// }

interface CoinbaseRawOrderBook {
  sequence: string;
  bids: string[][];
  asks: string[][];
}

interface GenericCoinbaseBookMessage {
  type: 'received' | 'open' | 'done' | 'match' | 'change' | 'stop';
  time: number; // timestamp in ms
  sequence: number;
  order_id: string; // order id
  price: number;
  side: 'buy' | 'sell';
}

export interface CoinbaseRecievedBookMessage extends GenericCoinbaseBookMessage {
  type: 'received';
  size: number;
  order_type: 'limit' | 'market' | string;
}

export interface CoinbaseOpenBookMessage extends GenericCoinbaseBookMessage {
  type: 'open';
  remaining_size: number;
}

export interface CoinbaseDoneBookMessage extends GenericCoinbaseBookMessage {
  type: 'done';
  reason: 'filled' | 'cancelled' | string;
  remaining_size: number;
}

export interface CoinbaseMatchBookMessage extends GenericCoinbaseBookMessage {
  type: 'match';
  maker_order_id: string;
  taker_order_id: string;
  size: number;
}

export interface CoinbaseChangeBookMessage extends GenericCoinbaseBookMessage {
  type: 'change';
  new_size?: number;
  old_size?: number;
  new_funds?: number;
  old_funds?: number;
}

export interface CoinbaseStopBookMessage extends GenericCoinbaseBookMessage {
  type: 'stop';
}

export type CoinbaseBookMessage =
  | CoinbaseRecievedBookMessage
  | CoinbaseOpenBookMessage
  | CoinbaseDoneBookMessage
  | CoinbaseChangeBookMessage
  | CoinbaseMatchBookMessage
  | GenericCoinbaseBookMessage;
