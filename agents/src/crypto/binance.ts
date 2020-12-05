import axios from 'axios';

import { WinstonModuleLog } from '../config/winston';
import { binanceDatabase } from '../config/influx';
import { BinanceApiConfig } from '../config/api';

import { CurrencyPairs } from './crypto';
import { AgentError, AgentMessageError } from '../agent';
import { PriceTickEntry } from '.';

import { WebsocketAgent, websocketAgent, WebsocketAgentHandlers } from './websocket';
import cryptoNdjson from '../data/ndjson/crypto';

const logger = WinstonModuleLog('binance.agent');

const validateRawPriceTick = (msg: Partial<BinanceRawPriceTickEntry>): boolean => {
  if (!msg || !msg.stream || !msg.data) return false;
  return ['E', 'p', 'P', 'w', 'x', 'c', 'Q', 'b', 'B', 'a', 'A', 'o', 'h', 'l', 'v', 'q', 'O', 'C', 'n'].every(
    (key) =>
      Object.keys(msg.data || {}).includes(key) &&
      !!msg.data &&
      !!msg.data[key as keyof BinanceRawPriceTickEntry['data']],
  );
};

/**
 * Parses a raw price tick
 * @param { Partial<BinanceRawPriceTickEntry> } msg   raw message can be anything
 * @returns { [ BinancePriceTickEntry, string ] }     price tick entry and currency pair
 * @throws { AgentMessageError | AgentError }
 */
const parseRawPriceTick = (msg: Partial<BinanceRawPriceTickEntry>): [BinancePriceTickEntry, string] => {
  // Proper ticker message
  if (!validateRawPriceTick(msg)) {
    logger.warning(`Got invalid message: ${JSON.stringify(msg, null, 2)}`);
    throw new AgentMessageError('Got invalid message from Binance websocket', msg);
  }

  const validatedMsg = msg.data as BinanceRawPriceTickEntry['data'];

  // Get the currency pair
  const productID = (msg.stream as string).split('@')[0];
  const currencyPair = Object.values(CurrencyPairs).find(
    (c) => c.toUpperCase().replace('-', '') === productID.toUpperCase(),
  );
  if (!currencyPair) throw new AgentError('Currency pair unsupported');

  // Extract fields from ticker message
  const time = parseFloat(`${validatedMsg.E}`);
  const price_delta_24h = parseFloat(`${validatedMsg.p}`);
  const price_delta_pct_24h = parseFloat(`${validatedMsg.P}`);
  const weighted_avg_price_24h = parseFloat(`${validatedMsg.w}`);
  const first_price_24h = parseFloat(`${validatedMsg.x}`);
  const price = parseFloat(`${validatedMsg.c}`);
  const amount = parseFloat(`${validatedMsg.Q}`);
  const best_bid = parseFloat(`${validatedMsg.b}`);
  const best_bid_amount = parseFloat(`${validatedMsg.B}`);
  const best_ask = parseFloat(`${validatedMsg.a}`);
  const best_ask_amount = parseFloat(`${validatedMsg.A}`);
  const open_price_24h = parseFloat(`${validatedMsg.o}`);
  const high_price_24h = parseFloat(`${validatedMsg.h}`);
  const low_price_24h = parseFloat(`${validatedMsg.l}`);
  const base_volume_24h = parseFloat(`${validatedMsg.v}`);
  const volume_24h = parseFloat(`${validatedMsg.q}`);
  const stats_open_time = parseFloat(`${validatedMsg.O}`);
  const stats_close_time = parseFloat(`${validatedMsg.C}`);
  const total_trades = parseFloat(`${validatedMsg.n}`);

  // Create db entry
  const tickerEntry: BinancePriceTickEntry = {
    time,
    price_delta_24h,
    price_delta_pct_24h,
    weighted_avg_price_24h,
    first_price_24h,
    price,
    amount,
    best_bid,
    best_bid_amount,
    best_ask,
    best_ask_amount,
    open_price_24h,
    high_price_24h,
    low_price_24h,
    base_volume_24h,
    volume_24h,
    stats_open_time,
    stats_close_time,
    total_trades,
  };

  return [tickerEntry, currencyPair];
};

/**
 * Get supported products from Binance API and local definitions
 * @returns {Promise<string[]>} list of product ids (currency pairs)
 */
const getBinanceProducts = (): Promise<string[]> => {
  // Get supported product ids from api
  return axios
    .get(`${BinanceApiConfig.baseUri}/api/v3/exchangeInfo`)
    .then((res) => res.data)
    .then((exchangeInfo) => exchangeInfo.symbols.map((symbolData: any) => symbolData.symbol))
    .then((symbolIDs: string[]) => {
      const allowedIDs = Object.values(CurrencyPairs).map((currencyPair) => currencyPair.replace('-', ''));
      return symbolIDs.filter((symbolID) => allowedIDs.includes(symbolID));
    });
};

/**
 * Subscribes to ticker stream
 * @param {BinanceTickerAgentHandlers} handlers  agent event handlers
 * @returns {Promise<BinanceAgent>}
 */
export const subscribeTicker = (handlers: BinanceTickerAgentHandlers): Promise<BinanceAgent> => {
  // Connect to influx database
  // const { addEntry } = await connectCryptoInflux(binanceDatabase);
  return getBinanceProducts().then((productIDs: string[]) => {
    if (productIDs.length === 0) throw new Error('No currency pairs provided for binance agent!');

    // Define currency pairs string for uri
    const productIDsString = productIDs
      .map((p: string) => `${p}@ticker`)
      .join('/')
      .toLowerCase();

    // Define subscription uri from currency pairs
    const subscriptionURI = `${BinanceApiConfig.wsUri}/stream?streams=${productIDsString}`;

    /**
     * Define websocket message handler to parse ticks
     * @param {any} msg  message to parse
     */
    const onMessage = (msg: any): void => {
      const [tickEntry, currencyPair] = parseRawPriceTick(msg as BinanceRawPriceTickEntry);
      handlers.onTickerEntry(tickEntry, currencyPair);
    };

    // Define websocket agent handlers
    const wsHandlers: WebsocketAgentHandlers = {
      onOpen: () => (handlers.onOpen ? handlers.onOpen() : undefined),
      onMessage,
      onClose: () => (handlers.onClose ? handlers.onClose : undefined),
    };

    // Create websocket agent and return binance agent
    const wsAgent = websocketAgent('Binance', subscriptionURI, wsHandlers);
    const agent: BinanceAgent = {
      ...wsAgent,
    };
    return agent;
  });
};

/**
 * Default config defines data handler for default agent subscriptions
 * @returns {BinanceAgent}
 */
export default async (handlers: Partial<BinanceTickerAgentHandlers>) => {
  const { addTickerEntry, close } = await cryptoNdjson(binanceDatabase);
  const allHandlers: BinanceTickerAgentHandlers = {
    ...handlers,
    onTickerEntry: addTickerEntry,
  };
  const wsAgent = await subscribeTicker(allHandlers);
  const stop = () =>
    wsAgent
      .disconnect()
      .then(() => close())
      .then(() => undefined);

  const binanceAgent: BinanceAgent = {
    ...wsAgent,
    disconnect: stop,
  };

  return binanceAgent;
};

export interface BinanceAgent extends WebsocketAgent {}

export interface BinanceTickerAgentHandlers {
  onTickerEntry: (entry: BinancePriceTickEntry, currencyPair: string) => void;
  onOpen?: () => void;
  onClose?: () => void;
}

export interface BinancePriceTickEntry extends PriceTickEntry {
  best_ask_amount: number;
  best_bid_amount: number;

  price_delta_24h: number;
  price_delta_pct_24h: number;
  weighted_avg_price_24h: number;
  first_price_24h: number;
  open_price_24h: number;
  high_price_24h: number;
  low_price_24h: number;
  base_volume_24h: number;

  stats_open_time: number;
  stats_close_time: number;
  total_trades: number;
}

export interface BinanceRawPriceTickEntry {
  stream: string;
  data: {
    e: string;
    E: number;
    s: string;
    p: string;
    P: string;
    w: string;
    x: string;
    c: string;
    Q: string;
    b: string;
    B: string;
    a: string;
    A: string;
    o: string;
    h: string;
    l: string;
    v: string;
    q: string;
    O: number;
    C: number;
    n: number;
  };
}
