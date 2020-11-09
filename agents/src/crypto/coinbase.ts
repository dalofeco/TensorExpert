import WebSocket from 'ws';
import { Exchanges } from '../constants/crypto';
import { PriceTickEntry } from '../model/crypto';
import influxConnect from '../data/influxdb';
import { WinstonModuleLog } from '../config/winston';
import { coinbaseDatabase } from '../config/influx';
import { CryptoAgent, OnPriceTickEntry, websocketAgent } from './agent';
import { AgentMessageError } from '../constants/errors';

const logger = WinstonModuleLog('coinbase-agent');

const ws_uri = 'wss://ws-feed.pro.coinbase.com';
const { currencyPairs } = Exchanges.COINBASE;

const validate_message = (msg: any): boolean => {
  if (!msg || msg.type !== 'ticker') return false;

  return ['price', 'volume_24h', 'low_24h', 'high_24h', 'product_id', 'best_bid', 'best_ask'].every((key) =>
    Object.keys(msg).includes(key),
  );
};

const onMessageFactory = (onEntry: OnPriceTickEntry) => (msg: any) => {
  // Proper ticker message
  if (msg && msg.type !== 'ticker') {
    logger.info(`Ignoring non-ticker message: ${JSON.stringify(msg, null, 2)}`);
    return Promise.resolve();
  }
  if (!validate_message(msg)) {
    logger.warning(`Got invalid message: ${JSON.stringify(msg, null, 2)}`);
    throw new AgentMessageError('Got invalid message from Coinbase websocket', msg);
  }

  // Get the currency pair
  const currencyPair = msg.product_id;

  // Create db entry
  const tickerEntry: PriceTickEntry = {
    time: Date.now() / 1000,
    price: msg.price,
    best_ask: msg.best_ask,
    best_bid: msg.best_bid,
    volume_24h: msg.volume_24h,
  };

  // Add price entry
  return onEntry(tickerEntry, currencyPair).catch((err) => {
    logger.crit('Influx database error when adding entry', err);
  });
};

const onOpen = (websocket: WebSocket): void => {
  logger.info('Opened websocket connection to Coinbase');
  const subscriptionMsg = JSON.stringify({
    type: 'subscribe',
    product_ids: currencyPairs,
    channels: ['ticker'],
  });
  websocket.send(subscriptionMsg);
  logger.info(`Sent subscription message: ${subscriptionMsg}`);
};

const onClose = (code: number, reason: string, websocket: WebSocket): void => {
  logger.info(`Closing websocket connection to Coinbase (Code ${code} - ${reason})`);
  const unsubscriptionMsg = JSON.stringify({
    type: 'unsubscribe',
    product_ids: currencyPairs,
    channels: ['ticker'],
  });
  websocket.send(unsubscriptionMsg);
  logger.info(`Sent unsubscription message: ${unsubscriptionMsg}`);
};

export const coinbaseAgent = async (onEntry?: OnPriceTickEntry): Promise<CoinbaseAgent> => {
  const { addPriceEntry } = await influxConnect(coinbaseDatabase);
  const onMessage = onMessageFactory(onEntry || addPriceEntry);
  const disconnect = websocketAgent('Coinbase', ws_uri, onMessage, onOpen, onClose);

  const agent: CoinbaseAgent = {
    disconnect,
  };
  return agent;
};

export interface CoinbaseAgent extends CryptoAgent {}

export default coinbaseAgent;
