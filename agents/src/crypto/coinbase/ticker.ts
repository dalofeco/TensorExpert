import { PriceTickEntry } from '..';
import { DataError } from '../../error';

export const a = 1;

/**
 * Parse an incoming raw ticker message
 * @param {any} msg  raw message from api
 * @returns {[CoinbasePriceTickEntry, string]}  parsed tick entry and currency pair
 * @throws {DataError}
 */

export const parseTickerMessage = (msg: any): [CoinbasePriceTickEntry, string] => {
  if (!msg) throw new DataError('No ticker message provided');
  if (msg.type !== 'ticker') throw new DataError(`Can't parse a non-ticker message: ${msg.type}`);

  // Define mandatory fields
  const mandatoryTickerFields = [
    'price',
    'volume_24h',
    'volume_30d',
    'open_24h',
    'low_24h',
    'high_24h',
    'product_id',
    'best_bid',
    'best_ask',
  ];

  // Validate mandatory fields are included
  mandatoryTickerFields
    .map((key) => [Object.keys(msg).includes(key), key])
    .forEach(([valid, key]) => {
      if (!valid) throw new DataError(`Mandatory price tick field ${key} is not provided`);
    });

  // Get the currency pair
  const currencyPair = msg.product_id;

  // Create db entry
  const tickerEntry: CoinbasePriceTickEntry = {
    time: Date.parse(msg.time),
    price: parseFloat(`${msg.price}`),
    amount: parseFloat(`${msg.last_size}`),
    best_ask: parseFloat(`${msg.best_ask}`),
    best_bid: parseFloat(`${msg.best_bid}`),
    volume_24h: parseFloat(`${msg.volume_24h}`),
    volume_30d: parseFloat(`${msg.volume_30d}`),
    sell_order: `${msg.side}`.toLowerCase() !== 'buy',
  };

  return [tickerEntry, currencyPair];
};

export interface CoinbasePriceTickEntry extends PriceTickEntry {
  sell_order: boolean;
  volume_30d: number;
}
