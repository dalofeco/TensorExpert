import { CoinbaseBookMessage } from '../../../crypto/coinbase/book';
import { createSubscription } from '../../../crypto/coinbase/subscribe';
import { CoinbasePriceTickEntry } from '../../../crypto/coinbase/ticker';
import { OrderBook } from '../../../schema';

describe('coinbase agent', () => {
  jest.setTimeout(15000);
  test('order book subscription', () => {
    return new Promise((resolve) => {
      let entries = 0;
      let exit = false;

      let ghettoExit: () => void = () => undefined;

      const onBookMessage = jest.fn().mockImplementation((bookMsg: CoinbaseBookMessage, currencyPair: string) => {
        if (!exit && entries > 10) {
          exit = true;
          return ghettoExit();
        }
        entries += 1;
        expect(currencyPair).toMatch('BTC-USD');
        expect(bookMsg.order_id).toBeDefined();
        expect(bookMsg.price).toBeDefined();
        expect(bookMsg.side).toBeDefined();
        expect(bookMsg.time).toBeDefined();
        expect(bookMsg.type).toBeDefined();
        return undefined;
      });

      const onOrderSnapshot = jest.fn().mockImplementation((book: OrderBook, currencyPair: string) => {
        expect(currencyPair).toMatch('BTC-USD');
        expect(book.sequence).toBeDefined();
        expect(book.asks).toBeDefined();
        expect(book.bids).toBeDefined();
        expect(Array.isArray(book.asks)).toBeTruthy();
        expect(Array.isArray(book.bids)).toBeTruthy();
        expect(book.bids.length).toBeGreaterThan(10);
        expect(book.asks.length).toBeGreaterThan(10);

        for (let i = 0; i < 10; i += 1) {
          const sampleAsk = book.asks[0];
          expect(sampleAsk.id).toBeDefined();
          expect(sampleAsk.price).toBeDefined();
          expect(sampleAsk.size).toBeDefined();

          expect(typeof sampleAsk.id).toMatch('string');
          expect(typeof sampleAsk.price).toMatch('number');
          expect(typeof sampleAsk.size).toMatch('number');
        }
      });

      return createSubscription(['full'], ['BTC-USD'], { onBookMessage, onOrderSnapshot }).then((agent) => {
        expect(typeof agent.disconnect).toMatch('function');
        ghettoExit = () => {
          expect(entries).toBeGreaterThan(5);
          expect(onBookMessage).toBeCalled();
          expect(onOrderSnapshot).toBeCalled();
          agent.disconnect().then(resolve);
        };
      });
    });
  });

  test('ticker subscription', () => {
    return new Promise((resolve) => {
      let entries = 0;
      let exit = false;

      let ghettoExit = () => Promise.resolve();
      const onTickerEntry = (tick: CoinbasePriceTickEntry, currencyPair: string) => {
        if (!exit && entries > 5) {
          exit = true;
          return ghettoExit();
        }
        entries += 1;
        expect(currencyPair).toMatch('BTC-USD');
        expect(tick.time).toBeDefined();
        expect(tick.amount).toBeDefined();
        expect(tick.best_ask).toBeDefined();
        expect(tick.best_bid).toBeDefined();
        expect(tick.price).toBeDefined();
        expect(tick.volume_24h).toBeDefined();
        expect(tick.volume_30d).toBeDefined();
        expect(tick.sell_order).toBeDefined();
        return Promise.resolve();
      };

      return createSubscription(['ticker'], ['BTC-USD'], { onTickerEntry }).then((agent) => {
        expect(typeof agent.disconnect).toMatch('function');
        ghettoExit = () => {
          expect(entries).toBeGreaterThan(5);
          return agent.disconnect().then(resolve);
        };
      });
    });
  });
});
