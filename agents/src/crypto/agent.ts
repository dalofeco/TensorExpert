import WebSocket from 'ws';
import { Agent, AgentHandlers } from '../agent';
import { WinstonModuleLog } from '../config/winston';
import { PriceTickEntry } from '.';

const logger = WinstonModuleLog('websocket-agent');

const infoInterval = 60000;

export interface CryptoAgent extends Agent {
  socket?: WebSocket;
  disconnect: () => Promise<void>;
}

export type OnPriceTickEntry = (entry: PriceTickEntry, currencyPair: string) => void;
export type CryptoAgentHandlers = AgentHandlers<PriceTickEntry, string>;

export const websocketAgent = (
  name: string,
  uri: string,
  onMessage: (...args: any) => void,
  onOpen?: (ws: WebSocket) => void,
  onClose?: (code: number, reason: string, ws: WebSocket) => void,
): CryptoAgent => {
  /**
   * Starts the agent websocket connection
   * @returns {() => void} function to stop the agent
   */

  logger.info(`${name} agent starting...`);

  const websocket = new WebSocket(uri);

  let processedEntries = 0;
  let intervalProcessedEntries = 0;
  let statusInterval: NodeJS.Timeout | undefined;

  const onInterval = () => {
    logger.info(
      `${name} agent processed ${intervalProcessedEntries}/${processedEntries} entries in the last ${
        infoInterval / 1000
      } seconds`,
    );
    intervalProcessedEntries = 0;
  };

  // Define open handler
  const onOpenHandler = () => {
    // Run on open handler if defined
    if (onOpen) onOpen(websocket);
    else logger.info(`Connection with ${name} opened`);

    // Define status interval for logging
    statusInterval = setInterval(onInterval, infoInterval);
  };

  // Define message handler
  const onMessageHandler = (data: String | Buffer | ArrayBuffer | Buffer[]) => {
    const msg = JSON.parse(data.toString());
    onMessage(msg);
    processedEntries += 1;
    intervalProcessedEntries += 1;
  };

  // Define close handler
  const onCloseHandler = (code: number, reason: string) => {
    if (statusInterval) {
      clearInterval(statusInterval);
      statusInterval = undefined;
    }
    if (onClose) onClose(code, reason, websocket);
    else logger.info(`Connection with ${name} closed (code ${code} - ${reason || 'no reason'})`);
  };

  // Define error handler
  const onErrorHandler = (err: Error) => {
    logger.error(`An error occurred with ${name} agent's websocket connection`);
    logger.error(err);
  };

  // Set message handler
  websocket.on('open', onOpenHandler);
  websocket.on('message', onMessageHandler);
  websocket.on('close', onCloseHandler);
  websocket.on('error', onErrorHandler);
  websocket.on('unexpected-response', logger.warning);

  // Return function to stop agent
  const stop_agent = () =>
    new Promise<void>((resolve) => {
      if (websocket) {
        websocket.on('close', () => {
          logger.info(`Agent connection ${name} closed`);
          resolve();
        });
        websocket.close();
      } else {
        logger.info('No connection to close!');
        resolve();
      }
    });

  return {
    socket: websocket,
    disconnect: stop_agent,
  };
};
