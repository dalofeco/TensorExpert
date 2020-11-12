import coinbaseAgent from '../../crypto/coinbase';
import { CoinbasePriceTickEntry, PriceTickEntry } from '../../crypto';

jest.mock('../../data/influxdb');
jest.mock('../../data/ndjson');

describe('coinbase agent', () => {
  test('connects and recieves data from coinbase websocket server', () => {
    return new Promise((resolve) => {
      let entries = 0;
      let exit = false;

      let ghettoExit = () => Promise.resolve();
      const onEntry = (tickRaw: PriceTickEntry) => {
        if (!exit && entries > 5) {
          exit = true;
          return ghettoExit();
        }
        entries += 1;
        const tick = tickRaw as CoinbasePriceTickEntry;
        expect(tick.time).toBeDefined();
        expect(tick.amount).toBeDefined();
        expect(tick.best_ask).toBeDefined();
        expect(tick.best_bid).toBeDefined();
        expect(tick.price).toBeDefined();
        expect(tick.volume_24h).toBeDefined();
        expect(tick.volume_30d).toBeDefined();
        expect(tick.sell_order).toBeDefined();
        return Promise.resolve;
      };

      return coinbaseAgent({ onEntry }).then((agent) => {
        expect(typeof agent.disconnect).toMatch('function');
        ghettoExit = () => {
          expect(entries).toBeGreaterThan(5);
          return agent.disconnect().then(resolve);
        };
      });
    });
  });
});
