import * as config from './config/env';
import logger from './config/winston';
import { start, stop } from './manager';

const main = () => {
  logger.info(`Starting TensorExpert Agents v${config.version}`);

  start();

  process.on('SIGTERM', () => {
    stop();
    logger.info('TensorExpert Agents Stopped');
    process.exit(0);
  });
};

// Main Entrypoint
if (require.main === module) {
  main();
}
