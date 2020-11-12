import Stream from 'stream';
import logger from '../../config/winston';
import { PriceTickEntry } from '../../crypto';
import * as ndjson from '../../data/ndjson';
import wait from '../utils/wait';

describe('ndjson file format', () => {
  jest.mock('fs', () => {
    const fsModule = {
      content: '',
      createWriteStream: jest.fn().mockImplementation(() => {
        const stream = new Stream.Writable();
        stream._write = (chunk, _encoding, cb) => {
          logger.info('Wrigint grnaglalgnbfr');
          fsModule.content += chunk;
          cb();
        };
        return stream;
      }),
    };

    return fsModule;
  });

  test('write 100 price ticks to ndjson file', async () => {
    expect.assertions(5);
    const cryptoNdjson = ndjson.cryptoNdjson('TEST');
    for (let i = 0; i < 10; i += 1) {
      const tick: PriceTickEntry = {
        amount: i * 0.3,
        time: Date.now() - i * 3000,
        price: i * 500,
        best_ask: i / 20,
        best_bid: i + 20394,
        volume_24h: 23,
      };
      cryptoNdjson.addEntry(tick, 'BTC-USD');
    }

    await wait(5000);

    // eslint-disable-next-line global-require
    const fs = require('fs');
    expect(typeof fs.content).toMatch('string');
    expect(fs.content).toBeTruthy();
    expect(fs.content.length).toBeGreaterThan(0);
    expect(fs.content.split('\n').length).toBeGreaterThan(0);
    const parseEntry = JSON.parse(fs.content.split('\n')[0]);
    expect(parseEntry).toBeTruthy();
  });
});
