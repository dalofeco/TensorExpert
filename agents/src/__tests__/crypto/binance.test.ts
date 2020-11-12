import binanceAgent from '../../crypto/binance';
import { BinancePriceTickEntry, PriceTickEntry } from '../../crypto';

jest.mock('../../data/influxdb');
jest.mock('../../data/ndjson');
describe('binance agent', () => {
  test('connects and recieves data from binance websocket server', () => {
    return new Promise((resolve) => {
      let entries = 0;
      let exit = false;

      let ghettoExit = () => Promise.resolve();
      const onEntry = (tickRaw: PriceTickEntry) => {
        if (!exit && entries > 5) {
          exit = true;
          return ghettoExit();
        }

        const tick = tickRaw as BinancePriceTickEntry;
        entries += 1;
        expect(tick.time).toBeDefined();
        expect(tick.amount).toBeDefined();
        expect(tick.best_ask).toBeDefined();
        expect(tick.best_bid).toBeDefined();
        expect(tick.price).toBeDefined();
        expect(tick.volume_24h).toBeDefined();
        expect(tick.base_volume_24h).toBeDefined();
        expect(tick.best_ask_amount).toBeDefined();
        expect(tick.best_bid_amount).toBeDefined();
        expect(tick.first_price_24h).toBeDefined();
        expect(tick.high_price_24h).toBeDefined();
        expect(tick.low_price_24h).toBeDefined();
        expect(tick.open_price_24h).toBeDefined();
        expect(tick.price_delta_24h).toBeDefined();
        expect(tick.price_delta_pct_24h).toBeDefined();
        expect(tick.stats_close_time).toBeDefined();
        expect(tick.stats_open_time).toBeDefined();
        expect(tick.total_trades).toBeDefined();
        expect(tick.weighted_avg_price_24h).toBeDefined();
        return Promise.resolve();
      };

      // Define binance agent
      binanceAgent({ onEntry }).then((agent) => {
        expect(typeof agent.disconnect).toMatch('function');
        ghettoExit = () => {
          expect(entries).toBeGreaterThan(5);
          return agent.disconnect().then(resolve);
        };
      });
    });
  });
});
