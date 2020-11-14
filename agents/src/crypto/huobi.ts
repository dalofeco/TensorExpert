// import axios from 'axios';
// import WebSocket from 'ws';

// import { CoinbaseApiConfig, HuobiApiConfig } from '../config/api';
// import { WinstonModuleLog } from '../config/winston';

// import { CurrencyPairs } from './crypto';

// import { WebsocketAgent, CryptoAgentHandlers, OnPriceTickEntry, websocketAgent } from './websocket';
// import { cryptoNdjson } from '../data/ndjson';
// import { AgentMessageError } from '../agent';
// import { PriceTickEntry } from '.';

// const logger = WinstonModuleLog('coinbase-agent');

// const validate_message = (msg: any): boolean => {
//   if (!msg || msg.type !== 'ticker') return false;

//   return ['id', 'amount', 'count', 'open', 'close', 'low', 'high', 'vol'].every((key) =>
//     Object.keys(msg).includes(key),
//   );
// };

// const onMessageFactory = (onEntry: OnPriceTickEntry) => (msg: any) => {

//   // Non-ticker message
//   if (msg && !msg.tick) return logger.debug(`Ignoring non-ticker message: ${JSON.stringify(msg, null, 2)}`);

//   // Proper ticker message
//   if (!validate_message(msg)) {
//     logger.warning(`Got invalid message: ${JSON.stringify(msg, null, 2)}`);
//     throw new AgentMessageError('Got invalid message from Huobi websocket', msg);
//   }

//   // Get the currency pair
//   const currencyPairLower = msg.ch?.split('.')[1];
//   const currencyPair = Object.values(CurrencyPairs).find(c => c.replace('-', '').toLowerCase() === currencyPairLower);
//   if (!currencyPair) return logger.error(`Recieved message for unsupported currency pair: ${currencyPairLower}`);

//   // Create db entry
//   const tickerEntry: HuobiPriceTickEntry = {
//     exchange: 'huobi',
//     currency_pair: currencyPair.toLowerCase(),
//     time: parseFloat(`${msg.id}`),
//     price: parseFloat(`${msg.close}`),
//     amount: parseFloat(`${msg.last_size}`),
//     best_ask: parseFloat(`${msg.best_ask}`),
//     best_bid: parseFloat(`${msg.best_bid}`),
//     volume_24h: parseFloat(`${msg.volume_24h}`),
//   };

//   // Add price entry
//   try {
//     onEntry(tickerEntry, currencyPair);
//   } catch (err) {
//     logger.crit('Error when adding entry', { error: err });
//   }
//   return undefined;
// };

// const onOpenFactory = (productIDs: string[]) => (websocket: WebSocket): void => {
//   logger.info('Opened websocket connection to Coinbase');
//   const subscriptionMsg = JSON.stringify({
//     type: 'subscribe',
//     product_ids: productIDs,
//     channels: ['ticker'],
//   });
//   websocket.send(subscriptionMsg);
//   logger.info('Sent subscription message');
// };

// export const coinbaseAgent = (handlers: CryptoAgentHandlers): Promise<CoinbaseAgent> => {
//   // Connect to influx database
//   const { addEntry } = cryptoNdjson(coinbaseDatabase);

//   // Get supported product ids from api
//   return axios
//     .get(`${CoinbaseApiConfig.base_uri}${CoinbaseApiConfig.}`)
//     .then((res) => res.data)
//     .then((products) => products.map((p: any) => p.id))
//     .then((productIDs: string[]) => productIDs.filter((pid) => Object.values(CurrencyPairs).includes(pid)))
//     .then((currencyPairs: string[]) => {
//       if (currencyPairs.length === 0) throw new Error('No currency pairs provided for coinbase agent!');

//       const onMessageEntry = (tickEntry: PriceTickEntry, currencyPair: string): void => {
//         if (handlers.onEntry) handlers.onEntry(tickEntry, currencyPair);
//         return addEntry(tickEntry, currencyPair);
//       };
//       const onMessage = onMessageFactory(onMessageEntry);
//       const wsAgent = websocketAgent(
//         'Coinbase',
//         CoinbaseApiConfig.ws_uri,
//         onMessage,
//         onOpenFactory(currencyPairs),
//         handlers.onClose,
//       );

//       const disconnect = () => {
//         // Send unsubscription message
//         const unsubscriptionMsg = JSON.stringify({
//           type: 'unsubscribe',
//           product_ids: currencyPairs,
//           channels: ['ticker'],
//         });
//         if (wsAgent.socket) {
//           wsAgent.socket?.send(unsubscriptionMsg);
//           logger.debug('Sent unsubscription message');
//         }
//         return wsAgent.disconnect();
//       };

//       const agent: CoinbaseAgent = {
//         ...wsAgent,
//         disconnect,
//       };
//       return agent;
//     });
// };

// export interface CoinbaseAgent extends WebsocketAgent {}

// export default coinbaseAgent;

// export interface HuobiPriceTickEntry extends PriceTickEntry {

// }
