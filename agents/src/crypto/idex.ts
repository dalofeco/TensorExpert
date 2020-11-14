import * as idex from '@idexio/idex-sdk';
import { PriceTickEntry } from '.';

export const idexAgent = () => {
  const ws = new idex.WebSocketClient({});
  ws.connect().then((client) => {
    client.subscribe(['tickers']);
  });
};

export interface IdexPriceTickEntry extends PriceTickEntry {}
