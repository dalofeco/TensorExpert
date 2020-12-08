import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import ndjson from 'ndjson';
import { obj as PumpifyObject } from 'pumpify';
import { path_config } from '../../../config/env';
import { getStream } from '../../../data/ndjson/stream';

const TestObjects = [{ dada: 1, dodo: 3, dudud: 4.345 }, { rob: 'bgfielabf' }];

// Define filepath for streamed file
const filepath = path.join(path_config.ndjson_data, 'arbitrary-test.ndjson.gz');

describe('ndjson stream', () => {
  beforeEach(() => {
    if (fs.existsSync(filepath)) fs.unlinkSync(filepath);
  });

  afterAll(() => {
    if (fs.existsSync(filepath)) fs.unlinkSync(filepath);
  });

  test('write arbitrary json objects to stream', async () => {
    // One for each test object plus additional
    expect.assertions(TestObjects.length + 1);

    // Delete file if exists
    if (fs.existsSync(filepath)) fs.unlinkSync(filepath);

    // Define managed stream
    const managedStream = await getStream(filepath, 'arbitrary-test');

    // Assert returned stream
    expect(managedStream).toBeTruthy();

    // Write each test object
    TestObjects.forEach((testObject) => {
      managedStream.stream.write(testObject);
    });

    // Close stream
    await managedStream.close();

    // Validate file contents
    const gunzip = zlib.createGunzip();
    const ndjsonFileStream = fs.createReadStream(filepath);

    return new Promise((resolve, reject) => {
      const test_pipeline = new PumpifyObject(ndjsonFileStream, gunzip, ndjson.parse());

      test_pipeline.on('data', (data) => {
        expect(TestObjects.filter((to) => JSON.stringify(to) === JSON.stringify(data)).length).toBe(1);
      });

      test_pipeline.on('error', (err) => {
        reject(err);
      });

      test_pipeline.on('end', () => {
        resolve();
      });
    });
  });
});
