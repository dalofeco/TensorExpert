import axios from 'axios';
import WebSocket from 'ws';

import { CoinbaseAPI } from '../config/api';
import { coinbaseDatabase } from '../config/influx';
import { WinstonModuleLog } from '../config/winston';

import { CurrencyPairs } from './crypto';
import { CoinbasePriceTickEntry, PriceTickEntry } from '.';

import { CryptoAgent, CryptoAgentHandlers, OnPriceTickEntry, websocketAgent } from './agent';
import { connectCryptoInflux } from '../data/influxdb';
import { AgentMessageError } from '../agent';

const logger = WinstonModuleLog('coinbase-agent');

const validate_message = (msg: any): boolean => {
  if (!msg || msg.type !== 'ticker') return false;

  return ['price', 'volume_24h', 'open_24h', 'low_24h', 'high_24h', 'product_id', 'best_bid', 'best_ask'].every((key) =>
    Object.keys(msg).includes(key),
  );
};

const onMessageFactory = (onEntry: OnPriceTickEntry) => (msg: any) => {
  // Proper ticker message
  if (msg && msg.type === 'subscriptions') {
    logger.info('Subscription acknowledged by Coinbase API');
    return Promise.resolve();
  }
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

  // Add price entry
  return onEntry(tickerEntry, currencyPair).catch((err) => {
    logger.crit('Influx database error when adding entry', err);
  });
};

const onOpenFactory = (productIDs: string[]) => (websocket: WebSocket): void => {
  logger.info('Opened websocket connection to Coinbase');
  const subscriptionMsg = JSON.stringify({
    type: 'subscribe',
    product_ids: productIDs,
    channels: ['ticker'],
  });
  websocket.send(subscriptionMsg);
  logger.info('Sent subscription message');
};

export const coinbaseAgent = async (handlers: CryptoAgentHandlers): Promise<CoinbaseAgent> => {
  // Connect to influx database
  const { addEntry } = await connectCryptoInflux(coinbaseDatabase);

  // Get supported product ids from api
  return axios
    .get(`${CoinbaseAPI.base_uri}/products`)
    .then((res) => res.data)
    .then((products) => products.map((p: any) => p.id))
    .then((productIDs: string[]) => productIDs.filter((pid) => Object.values(CurrencyPairs).includes(pid)))
    .then((currencyPairs: string[]) => {
      if (currencyPairs.length === 0) throw new Error('No currency pairs provided for coinbase agent!');

      const onMessageEntry = (tickEntry: PriceTickEntry, currencyPair: string): Promise<void> => {
        if (handlers.onEntry) handlers.onEntry(tickEntry, currencyPair);
        return addEntry(tickEntry, currencyPair);
      };
      const onMessage = onMessageFactory(onMessageEntry);
      const wsAgent = websocketAgent(
        'Coinbase',
        CoinbaseAPI.ws_uri,
        onMessage,
        onOpenFactory(currencyPairs),
        handlers.onClose,
      );

      const disconnect = () => {
        // Send unsubscription message
        const unsubscriptionMsg = JSON.stringify({
          type: 'unsubscribe',
          product_ids: currencyPairs,
          channels: ['ticker'],
        });
        if (wsAgent.socket) {
          wsAgent.socket?.send(unsubscriptionMsg);
          logger.debug('Sent unsubscription message');
        }
        return wsAgent.disconnect();
      };

      const agent: CoinbaseAgent = {
        ...wsAgent,
        disconnect,
      };
      return agent;
    });
};

export interface CoinbaseAgent extends CryptoAgent {}

export default coinbaseAgent;
