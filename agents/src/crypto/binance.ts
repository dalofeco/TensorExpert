import axios from 'axios';

import { WinstonModuleLog } from '../config/winston';
import { binanceDatabase } from '../config/influx';
import { BinanceAPI } from '../config/api';

import { CurrencyPairs } from './crypto';
import { AgentMessageError } from '../agent';
import { BinancePriceTickEntry, PriceTickEntry } from '.';

import { CryptoAgent, CryptoAgentHandlers, OnPriceTickEntry, websocketAgent } from './agent';
import { cryptoNdjson } from '../data/ndjson';

const logger = WinstonModuleLog('binance-agent');

const validate_message = (msg: Partial<BinanceMessage>): boolean => {
  if (!msg || !msg.stream || !msg.data) return false;
  return ['E', 'p', 'P', 'w', 'x', 'c', 'Q', 'b', 'B', 'a', 'A', 'o', 'h', 'l', 'v', 'q', 'O', 'C', 'n'].every(
    (key) => Object.keys(msg.data || {}).includes(key) && !!msg.data && !!msg.data[key as keyof BinanceMessage['data']],
  );
};

const onMessageFactory = (onEntry: OnPriceTickEntry) => (msg: Partial<BinanceMessage>): void => {
  // Proper ticker message
  if (!validate_message(msg)) {
    logger.warning(`Got invalid message: ${JSON.stringify(msg, null, 2)}`);
    throw new AgentMessageError('Got invalid message from Binance websocket', msg);
  }

  const validatedMsg = msg.data as BinanceMessage['data'];

  // Get the currency pair
  const productID = (msg.stream as string).split('@')[0];
  const currencyPair = Object.values(CurrencyPairs).find(
    (c) => c.toUpperCase().replace('-', '') === productID.toUpperCase(),
  );
  if (!currencyPair) throw new Error('Currency pair unsupported');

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

  // Add price entry
  try {
    onEntry(tickerEntry, currencyPair);
  } catch (err) {
    logger.crit('An error when adding entry', err);
  }
};

export const binanceAgent = (handlers: CryptoAgentHandlers): Promise<BinanceAgent> => {
  // Connect to influx database
  // const { addEntry } = await connectCryptoInflux(binanceDatabase);

  // Get supported product ids from api
  return axios
    .get(`${BinanceAPI.base_uri}/api/v3/exchangeInfo`)
    .then((res) => res.data)
    .then((exchangeInfo) => exchangeInfo.symbols.map((symbolData: any) => symbolData.symbol))
    .then((symbolIDs: string[]) => {
      const allowedIDs = Object.values(CurrencyPairs).map((currencyPair) => currencyPair.replace('-', ''));
      return symbolIDs.filter((symbolID) => allowedIDs.includes(symbolID));
    })
    .then((productIDs: string[]) => {
      if (productIDs.length === 0) throw new Error('No currency pairs provided for binance agent!');

      // Define currency pairs string for uri
      const productIDsString = productIDs
        .map((p: string) => `${p}@ticker`)
        .join('/')
        .toLowerCase();

      // Define subscription uri from currency pairs
      const subscriptionURI = `${BinanceAPI.ws_uri}/stream?streams=${productIDsString}`;

      const onMessageEntry = (tickEntry: PriceTickEntry, currencyPair: string): void => {
        if (handlers.onEntry) handlers.onEntry(tickEntry, currencyPair);
        const { addEntry } = cryptoNdjson(binanceDatabase);
        return addEntry(tickEntry, currencyPair);
      };

      const onMessage = onMessageFactory(onMessageEntry);
      const wsAgent = websocketAgent('Binance', subscriptionURI, onMessage, handlers.onOpen, handlers.onClose);
      const agent: BinanceAgent = {
        ...wsAgent,
      };
      return agent;
    });
};

export interface BinanceAgent extends CryptoAgent {}

export default binanceAgent;

export interface BinanceMessage {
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
