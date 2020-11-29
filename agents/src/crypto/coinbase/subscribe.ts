import WebSocket from 'ws';
import { CoinbaseApiConfig } from '../../config/api';
import { WinstonModuleLog } from '../../config/winston';
import { WebsocketAgent, websocketAgent, WebsocketAgentHandlers } from '../websocket';
import { cryptoNdjson } from '../../data/ndjson/crypto';
import { AgentError } from '../../agent';
import { CoinbaseBookMessage, getOrderBook, parseBookMessage } from './book';
import { CoinbasePriceTickEntry, parseTickerMessage } from './ticker';
import { getCoinbaseProducts } from './products';
import { OrderBook } from '../../schema';

// Define module logger
const logger = WinstonModuleLog('crypto.coinbase');

/**
 * Subscribe to specified channels via websocket api
 * @param {string[]} channels     channels to subscribe to (full, ticker...)
 * @param {string[]} productIds   currency pairs of interest
 * @param {CoinbaseSubscriptionHandlers} handlers
 * @returns {WebsocketAgent} disconnect function
 */
export const createSubscription = async (
  channels: string[],
  productIds: string[],
  handlers: CoinbaseSubscriptionHandlers,
): Promise<CoinbaseWebsocketAgent> => {
  /**
   * Message handler for subscriptions message type
   * @param {string} msg
   */
  const onSubscriptionsMsg = (msg: any) => {
    logger.debug('Got subscriptions msg from Coinbase');
    const channelNames = Array.isArray(msg.channels) ? msg.channels.map((c: any) => c.name) : [];
    if (handlers.onSubscribe) handlers.onSubscribe(channelNames);
  };

  /**
   * Message handler for order book messages
   * @param {any} msg   raw ticker msg
   * @returns {void}
   */
  const onBookMsg = (msg: any): void => {
    // Add price entry
    try {
      const [bookMessage, currencyPair] = parseBookMessage(msg);
      if (handlers.onBookMessage) handlers.onBookMessage(bookMessage, currencyPair);
    } catch (err) {
      logger.error('Error handling order book message', { error: err });
    }
  };

  /**
   * Message handler for ticker messages
   * @param {any} msg   raw ticker msg
   * @returns {void}
   */
  const onTickerMsg = (msg: any): void => {
    // Add price entry
    try {
      const [tickerEntry, currencyPair] = parseTickerMessage(msg);
      if (handlers.onTickerEntry) handlers.onTickerEntry(tickerEntry, currencyPair);
    } catch (err) {
      logger.error('Error handling ticker entry', { error: err });
    }
  };

  /**
   * Raw websocket message handler
   * @param {any} msg   raw message recieved via socket
   */
  const onMessage = (msg: any): void => {
    try {
      // Subscription/unsubscription message
      if (msg && msg.type === 'subscriptions') return onSubscriptionsMsg(msg);
      if (msg && msg.type === 'ticker') return onTickerMsg(msg);
      if (msg && msg.type) return onBookMsg(msg);

      // Message type not handled
      logger.debug(`Unknown message: ${JSON.stringify(msg, null, 2)}`);
      return undefined;
    } catch (err) {
      logger.error('An error occurred handling a message', { error: err });
      return undefined;
    }
  };

  /**
   * Handler for websocket open event sends subscription data
   * @param {WebSocket} websocket   socket connection
   */
  const onOpen = (websocket: WebSocket) => {
    logger.debug('Opened new websocket connection to Coinbase');
    const subscriptionMsg = JSON.stringify({
      type: 'subscribe',
      product_ids: productIds,
      channels,
    });
    websocket.send(subscriptionMsg);
    logger.debug(`Sent ${channels} subscription message to Coinbase for ${productIds}`);
    if (handlers.onOpen) handlers.onOpen();
  };

  /**
   * Close event handler for websocket connection
   * @param {number} code     code for connection close from API
   * @param {string} reason   reason for connection close from API
   */
  const onClose = (code: number, reason: string): void => {
    logger.debug(`Closed ${channels} websocket connection with Coinbase (${code})`);
    if (handlers.onClose) handlers.onClose(code, reason);
  };

  // Define handlers object for websocket agent
  const wsHandlers: WebsocketAgentHandlers = {
    onOpen,
    onMessage,
    onClose,
  };

  // Get snapshot handler needed for full channel
  const snapshotHandler =
    handlers.onOrderSnapshot || (() => Promise.reject(new AgentError('No order book snapshot handler provided!')));

  // Get order book snapshot if subscribed to full
  if (channels.includes('full') && snapshotHandler) {
    const snapshotFetches = productIds.map((pid) => () =>
      getOrderBook(pid)
        .then((book) => snapshotHandler(book, pid))
        .then(() => logger.info(`Fetched ${pid} order book`)),
    );
    const rateLimitWait = 1500; // wait 1 second between order book snapshot requests

    let index = 0;
    let bookSnapshotInterval: NodeJS.Timeout;

    setInterval(() => {
      if (index < snapshotFetches.length) {
        try {
          snapshotFetches[index]();
        } catch (err) {
          logger.warning('Snapshot fetch failed; not incrementing rate limit');
        }
        index += 1;
      } else clearInterval(bookSnapshotInterval);
    }, rateLimitWait);
  }

  // Create the websocket agent with defined handlers
  const wsAgent = websocketAgent('Coinbase', CoinbaseApiConfig.wsUri, wsHandlers);
  const disconnect = () => {
    // Send unsubscription message
    const unsubscriptionMsg = JSON.stringify({
      type: 'unsubscribe',
      product_ids: productIds,
      channels,
    });
    if (wsAgent.socket) {
      wsAgent.socket.send(unsubscriptionMsg);
      logger.debug('Sent unsubscription message');
    }
    return wsAgent.disconnect();
  };

  return {
    ...wsAgent,
    disconnect,
  };
};

export default async () => {
  const { addTickerEntry, addOrderBookSnapshot, addOrderMessage } = await cryptoNdjson('coinbase');
  const channels = ['full', 'ticker'];
  const productIds = await getCoinbaseProducts();
  const handlers: CoinbaseSubscriptionHandlers = {
    onTickerEntry: addTickerEntry,
    onBookMessage: addOrderMessage,
    onOrderSnapshot: addOrderBookSnapshot,
  };
  return createSubscription(channels, productIds, handlers);
};

export interface CoinbaseSubscriptionHandlers {
  onSubscribe?: (channels: string[]) => void;
  onTickerEntry?: (tick: CoinbasePriceTickEntry, currencyPair: string) => void;
  onOrderSnapshot?: (orderBook: OrderBook, currencyPair: string) => void;
  onBookMessage?: (orderMsg: CoinbaseBookMessage, currencyPair: string) => void;
  onOpen?: () => void;
  onClose?: (code: number, reason: string) => void;
}

export interface CoinbaseWebsocketAgent extends WebsocketAgent {}
