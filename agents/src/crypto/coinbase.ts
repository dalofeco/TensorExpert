import axios from 'axios';
import WebSocket from 'ws';

import { CoinbaseAPI } from '../config/api';
import { coinbaseDatabase } from '../config/influx';
import { WinstonModuleLog } from '../config/winston';

import { CurrencyPairs } from '../constants/crypto';
import { AgentMessageError } from '../constants/errors';
import { CoinbasePriceTickEntry } from '../model/crypto';

import { CryptoAgent, OnPriceTickEntry, websocketAgent } from './agent';
import influxConnect from '../data/influxdb';

const logger = WinstonModuleLog('coinbase-agent');

const validate_message = (msg: any): boolean => {
  if (!msg || msg.type !== 'ticker') return false;

  return ['price', 'volume_24h', 'open_24h', 'low_24h', 'high_24h', 'product_id', 'best_bid', 'best_ask'].every((key) =>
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
  return onEntry(tickerEntry, currencyPair)
    .then(() => {
      logger.debug(`${currencyPair} - ${JSON.stringify(tickerEntry, null, 2)}`);
    })
    .catch((err) => {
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
  logger.info(`Sent subscription message: ${subscriptionMsg}`);
};

const onCloseFactory = (currencyPairs: string[]) => (code: number, reason: string, websocket: WebSocket): void => {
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
  // Connect to influx database
  const { addPriceEntry } = await influxConnect(coinbaseDatabase);

  // Get supported product ids from api
  return axios
    .get(`${CoinbaseAPI.base_uri}/products`)
    .then((res) => res.data)
    .then((products) => products.map((p: any) => p.id))
    .then((productIDs: string[]) => productIDs.filter((pid) => Object.values(CurrencyPairs).includes(pid)))
    .then((currencyPairs: string[]) => {
      if (currencyPairs.length === 0) throw new Error('No currency pairs provided for coinbase agent!');

      const onMessage = onMessageFactory(onEntry || addPriceEntry);
      const disconnect = websocketAgent(
        'Coinbase',
        CoinbaseAPI.ws_uri,
        onMessage,
        onOpenFactory(currencyPairs),
        onCloseFactory(currencyPairs),
      );

      const agent: CoinbaseAgent = {
        disconnect,
      };
      return agent;
    });
};

export interface CoinbaseAgent extends CryptoAgent {}

export default coinbaseAgent;
