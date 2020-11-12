import coinbaseAgent from '../../crypto/coinbase';
import { CoinbasePriceTickEntry, PriceTickEntry } from '../../crypto';
import wait from '../utils/wait';

jest.mock('../../data/influxdb');

describe('coinbase agent', () => {
  test('connects and disconnects to coinbase websocket server', async () => {
    let entries = 0;
    const onEntry = (tickRaw: PriceTickEntry) => {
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
      return Promise.resolve();
    };
    const agent = await coinbaseAgent({ onEntry });
    expect(typeof agent.disconnect).toMatch('function');

    await wait(2000);
    expect(entries).toBeGreaterThan(5);
    await agent.disconnect();
  });
});
