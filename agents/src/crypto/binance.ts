import { Exchanges } from '../constants/crypto';
import { PriceTickEntry } from '../model/crypto';
import influxConnect from '../data/influxdb';
import { CryptoAgent, OnPriceTickEntry, websocketAgent } from './agent';
import { WinstonModuleLog } from '../config/winston';
import { binanceDatabase } from '../config/influx';
import { AgentMessageError } from '../constants/errors';

const logger = WinstonModuleLog('binance-agent');

const { currencyPairs } = Exchanges.BINANCE;
const currencyPairsString = currencyPairs
  .map((p) => `${p}@ticker`)
  .join('/')
  .replace('-', '')
  .toLowerCase();
const ws_uri = `wss://stream.binance.com:9443/stream?streams=${currencyPairsString}`;

const validate_message = (msg: Partial<BinanceMessage>): boolean => {
  if (!msg || !msg.stream || !msg.data) return false;
  return ['a', 'A', 'b', 'B', 'q'].every((key) => Object.keys(msg.data || {}).includes(key));
};

const onMessageFactory = (onEntry: OnPriceTickEntry) => (msg: Partial<BinanceMessage>): Promise<void> => {
  // Proper ticker message
  if (!validate_message(msg)) {
    logger.warning(`Got invalid message: ${JSON.stringify(msg, null, 2)}`);
    throw new AgentMessageError('Got invalid message from Binance websocket', msg);
  }

  const validatedMsg = msg.data as BinanceMessage['data'];

  // Get the currency pair
  const currencyPair = (msg.stream as string).split('@')[0];

  const best_ask = typeof validatedMsg.a === 'string' ? parseFloat(validatedMsg.a) : validatedMsg.a;
  const ask_amount = typeof validatedMsg.A === 'string' ? parseFloat(validatedMsg.A) : validatedMsg.A;
  const best_bid = typeof validatedMsg.b === 'string' ? parseFloat(validatedMsg.b) : validatedMsg.b;
  const bid_amount = typeof validatedMsg.B === 'string' ? parseFloat(validatedMsg.B) : validatedMsg.B;
  const volume_24h = typeof validatedMsg.q === 'string' ? parseFloat(validatedMsg.q) : validatedMsg.q;

  const price = (best_bid * bid_amount + best_ask * ask_amount) / (bid_amount + ask_amount);

  // Create db entry
  const tickerEntry: PriceTickEntry = {
    time: Date.now() / 1000,
    price,
    best_ask,
    best_bid,
    volume_24h,
  };

  // Add price entry
  return onEntry(tickerEntry, currencyPair).catch((err) => {
    logger.crit('Influx database error when adding entry', err);
  });
};

export const binanceAgent = async (onEntry?: OnPriceTickEntry): Promise<BinanceAgent> => {
  const { addPriceEntry } = await influxConnect(binanceDatabase);
  const onMessage = onMessageFactory(onEntry || addPriceEntry);
  const disconnect = websocketAgent('Binance', ws_uri, onMessage);

  const agent: BinanceAgent = {
    disconnect,
  };

  return agent;
};

export interface BinanceAgent extends CryptoAgent {
  disconnect: () => Promise<void>;
}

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
