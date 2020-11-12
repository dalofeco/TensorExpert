import * as config from './config/env';
import { WinstonModuleLog } from './config/winston';
import { startAgents, startCryptoAgents, startTwitterAgent, stopAgents } from './manager';

// Define module logger
const logger = WinstonModuleLog('index');

// Main Entrypoint
if (require.main === module) {
  // Get action cli argument
  const action = process.argv.length > 2 ? process.argv[2] : 'all';
  let startFunc: () => Promise<void>;

  // Switch agents based on action arg
  if (action === 'all') {
    startFunc = startAgents;
  } else if (action === 'twitter') {
    startFunc = startTwitterAgent;
  } else if (action === 'crypto') {
    startFunc = startCryptoAgents;
  } else {
    logger.error(`Error: Recieved no valid action! Got: ${action}`);
    process.exit(1);
  }

  const stop = (): Promise<void> => {
    logger.info('Stopping tensorexpert agents...');
    return stopAgents().then(() => {
      logger.info('Agents stopped');
      process.exit(0);
    });
  };

  process.on('SIGTERM', stop);
  process.on('SIGINT', stop);

  logger.info(`Starting TensorExpert Agents v${config.version}`);
  startFunc().catch((err) => {
    logger.error('Caught an unhandled exception - stopping...', { error: err });
    stopAgents()
      .then(() => process.exit(1))
      .catch(logger.error);
  });
}
