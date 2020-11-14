/* eslint-disable import/first */

import { PriceTickEntry } from '../../crypto';
import cryptoNdjson from '../../data/ndjson/crypto';

const fs = require('fs');

jest.mock('fs');

describe('ndjson file format', () => {
  test('write 100 price ticks to ndjson file', async () => {
    fs.content = '';
    fs.mkdir.mockImplementation((_: unknown, cb: Function) => cb());
    fs.createWriteStream.mockImplementation(() => {
      return {
        on: () => undefined,
        close: () => undefined,
        write: (chunk: any) => {
          fs.content += chunk;
        },
      };
    });

    // eslint-disable-next-line global-require
    const samples = 100;
    const cryptoNdjsonHelper = await cryptoNdjson('TEST');

    // TODO: Find better samples for testing
    for (let i = 0; i < samples; i += 1) {
      const tick: PriceTickEntry = {
        amount: i * 0.3,
        time: Date.now() - i * 3000,
        price: i * 500,
        best_ask: i / 20,
        best_bid: i + 20394,
        volume_24h: 23,
      };
      cryptoNdjsonHelper.addTickerEntry(tick, 'BTC-USD');
    }

    cryptoNdjsonHelper.close();

    expect(typeof fs.content).toMatch('string');
    expect(fs.content).toBeTruthy();
    expect(fs.content.length).toBeGreaterThan(0);
    expect(fs.content.split('\n').length).toBe(samples + 1);
    const parseEntry = JSON.parse(fs.content.split('\n')[0]);
    expect(parseEntry).toBeTruthy();
  });
});
