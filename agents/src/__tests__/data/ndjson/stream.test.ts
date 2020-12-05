import fs from 'fs';
import path from 'path';
import { path_config } from '../../../config/env';

import { getStream } from '../../../data/ndjson/stream';

const TestObjects = [{ dada: 1, dodo: 3, dudud: 4.345 }, { rob: 'bgfielabf' }];

describe('ndjson stream', () => {
  test('write arbitrary json objects to stream', async () => {
    // One for each test object plus additional
    // expect.assertions(TestObjects.length + 1);

    // Define stream
    const filepath = path.join(path_config.ndjson_data, 'arbitrary-test.ndjson');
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
    const ndjsonFile = fs.openSync(filepath, 'r');
    const lines = ndjsonFile.toString().split('\n');
    for (let i = 0; i < lines.length && i < TestObjects.length; i += 1) {
      expect(JSON.parse(lines[i])).toBeTruthy();
    }
  });
});
