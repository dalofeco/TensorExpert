import WebSocket from 'ws';
import { WinstonModuleLog } from '../config/winston';
import { PriceTickEntry } from '../model/crypto';

const logger = WinstonModuleLog('websocket-agent');

const infoInterval = 60000;

export const websocketAgent = (
  name: string,
  uri: string,
  onMessage: (msg: any) => Promise<void>,
  onOpen?: (ws: WebSocket) => void,
  onClose?: (code: number, reason: string, ws: WebSocket) => void,
): (() => Promise<void>) => {
  /**
   * Starts the agent websocket connection
   * @returns {() => void} function to stop the agent
   */

  logger.info(`${name} agent starting...`);

  // Create connection and subscribe
  const websocket = new WebSocket(uri);

  let processedEntries = 0;
  let statusInterval: NodeJS.Timeout | undefined;

  const onInterval = () => {
    logger.info(`${name} agent processed ${processedEntries} entries in the last ${infoInterval / 1000} seconds`);
    processedEntries = 0;
  };

  // Define open handler
  const onOpenHandler = () => {
    if (onOpen) onOpen(websocket);
    else logger.info(`Connection with ${name} opened`);
    statusInterval = setInterval(onInterval, infoInterval);
  };

  // Define message handler
  const onMessageHandler = (data: String | Buffer | ArrayBuffer | Buffer[]) => {
    const msg = JSON.parse(data.toString());
    onMessage(msg).then(() => {
      processedEntries += 1;
    });
  };

  // Define close handler
  const onCloseHandler = (code: number, reason: string) => {
    if (onClose) onClose(code, reason, websocket);
    else logger.info(`Connection with ${name} closed: Code ${code} - ${reason}`);
    if (statusInterval) clearInterval(statusInterval);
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
      websocket.on('close', () => {
        logger.info(`Agent connection ${name} closed`);
        resolve();
      });
      websocket.close();
    });

  return stop_agent;
};

export interface CryptoAgent {
  disconnect: () => Promise<void>;
}

export type OnPriceTickEntry = (entry: PriceTickEntry, currencyPair: string) => Promise<void>;

export const genericAgent = () => ({});
