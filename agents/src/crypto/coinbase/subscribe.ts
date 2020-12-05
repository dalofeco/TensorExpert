import WebSocket from 'ws';
import { CoinbaseApiConfig } from '../../config/api';
import { WinstonModuleLog } from '../../config/winston';
import { WebsocketAgent, websocketAgent, WebsocketAgentHandlers } from '../websocket';
import cryptoNdjson from '../../data/ndjson/crypto';
import { AgentError } from '../../agent';
import { CoinbaseBookMessage, getOrderBook, parseBookMessage } from './book';
import { CoinbasePriceTickEntry, parseTickerMessage } from './ticker';
import { getCoinbaseProducts } from './products';
import { OrderBook } from '../../schema';
import { retryTask, retryTasks } from '../../utils';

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
  // Store last sequence number for full subscriptions
  const fullSequences: { [pid: string]: number } = {};
  productIds.forEach((pid) => {
    fullSequences[pid] = -1;
  });

  /**
   * Fetches the order book for a product id
   * @param {string} productId
   * @throws {Error}
   */
  const fetchOrderBook = (productId: string, _attempt = 1): Promise<void> => {
    // Get snapshot handler needed for full channel
    const snapshotHandler = handlers.onOrderSnapshot;
    if (!snapshotHandler) throw new AgentError('No order book snapshot handler provided!');

    return getOrderBook(productId)
      .then((book) => snapshotHandler(book, productId))
      .then(() => logger.info(`Fetched ${productId} order book`))
      .catch((err) => {
        logger.error(`Failed to get order book for ${productId}! Retrying...`, { error: err });
        throw err;
      });
  };

  // /**
  //  * Subscribes a product id to full channel
  //  * @param {string} productId
  //  * @throws {AgentError}
  //  */
  // const subscribeToFull = (productId: string, ws: WebSocket): Promise<void> => {
  //   // Send subscription message for full channel before getting snapshot
  //   ws.send(
  //     JSON.stringify({
  //       type: 'subscribe',
  //       product_ids: [productId],
  //       channels: ['full'],
  //     }),
  //   );

  //   // Get order book snapshot
  //   return fetchOrderBook(productId);
  // };

  // /**
  //  * Unsubscribes a product id from full channel
  //  * @param {string} productId
  //  * @param {WebsocketAgent} wsAgent
  //  * @throws {AgentError}
  //  */
  // // eslint-disable-next-line @typescript-eslint/no-unused-vars, no-unused-vars
  // const unsubscribeFromFull = (productId: string, ws: WebSocket): void => {
  //   // Get snapshot handler needed for full channel
  //   const snapshotHandler = handlers.onOrderSnapshot;
  //   if (!snapshotHandler) throw new AgentError('No order book snapshot handler provided!');

  //   // Send subscription message for full channel before getting snapshot
  //   ws.send(
  //     JSON.stringify({
  //       type: 'unsubscribe',
  //       product_ids: [productId],
  //       channels: ['full'],
  //     }),
  //   );
  // };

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
  const onBookMsg = (msg: any, _ws: WebSocket): void => {
    // Add price entry
    try {
      const [bookMessage, currencyPair] = parseBookMessage(msg);

      // Must be next message in sequence, or first (sequence === -1)
      if (fullSequences[currencyPair] === bookMessage.sequence - 1 || fullSequences[currencyPair] === -1) {
        // Update sequence number for currency pair and handle message
        fullSequences[currencyPair] = bookMessage.sequence;
        if (handlers.onBookMessage) handlers.onBookMessage(bookMessage, currencyPair);
      } else {
        logger.warning(`Got out of order sequence for ${currencyPair}; refetching order book`);
        retryTask(`Order book for ${currencyPair}`, () => fetchOrderBook(currencyPair), 10, 1000);
      }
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
  const onMessage = (msg: any, ws: WebSocket): void => {
    try {
      // Subscription/unsubscription message
      if (msg && msg.type === 'subscriptions') return onSubscriptionsMsg(msg);
      if (msg && msg.type === 'ticker') return onTickerMsg(msg);
      if (msg && msg.type) return onBookMsg(msg, ws);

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

  // Create the websocket agent with defined handlers
  const wsAgent = websocketAgent('Coinbase', CoinbaseApiConfig.wsUri, wsHandlers);

  // Get order book snapshot if subscribed to full
  if (channels.includes('full')) {
    const orderBookFetches = productIds.map((pid) => () => fetchOrderBook(pid));
    retryTasks('Coinbase Order Book Fetches', orderBookFetches, 10, 1000);
  }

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

export default async (handlers: Partial<CoinbaseSubscriptionHandlers>): Promise<CoinbaseWebsocketAgent> => {
  const { addTickerEntry, addOrderBookSnapshot, addOrderMessage, close: closeNdjson } = await cryptoNdjson('coinbase');
  const channels = ['full', 'ticker'];
  const productIds = await getCoinbaseProducts();
  const allHandlers: CoinbaseSubscriptionHandlers = {
    ...handlers,
    onTickerEntry: addTickerEntry,
    onBookMessage: addOrderMessage,
    onOrderSnapshot: addOrderBookSnapshot,
  };
  const wsAgent = await createSubscription(channels, productIds, allHandlers);
  const stop = () => wsAgent.disconnect().then(() => closeNdjson());

  const coinbaseAgent: CoinbaseWebsocketAgent = {
    ...wsAgent,
    disconnect: stop,
  };

  return coinbaseAgent;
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
