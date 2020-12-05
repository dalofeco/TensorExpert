import { WinstonModuleLog } from './config/winston';
import { Agent, AgentGenerator } from './agent';
import binanceAgent, { BinanceAgent, BinanceTickerAgentHandlers } from './crypto/binance';
import coinbaseAgent, { CoinbaseSubscriptionHandlers, CoinbaseWebsocketAgent } from './crypto/coinbase/subscribe';
import { filteredTwitterAgent, sampledTwitterAgent, TwitterAgent, TwitterAgentHandlers } from './twitter/agent';
import { wait } from './utils';

const COINBASE_AGENT_CONFIG: AgentConfig<CoinbaseSubscriptionHandlers, CoinbaseWebsocketAgent> = {
  name: 'coinbase',
  generator: coinbaseAgent,
};
const BINANCE_AGENT_CONFIG: AgentConfig<BinanceTickerAgentHandlers, BinanceAgent> = {
  name: 'binance',
  generator: binanceAgent,
};
const TWITTER_FILTER_AGENT_CONFIG: AgentConfig<TwitterAgentHandlers, TwitterAgent> = {
  name: 'twitter-filter',
  generator: filteredTwitterAgent,
};
const TWITTER_SAMPLE_AGENT_CONFIG: AgentConfig<TwitterAgentHandlers, TwitterAgent> = {
  name: 'twitter-sample',
  generator: sampledTwitterAgent,
};

const DEFAULT_AGENT_CONFIGS: AgentConfig[] = [
  COINBASE_AGENT_CONFIG,
  BINANCE_AGENT_CONFIG,
  TWITTER_FILTER_AGENT_CONFIG,
  TWITTER_SAMPLE_AGENT_CONFIG,
];

const logger = WinstonModuleLog('manager');

// Keep track of started agents for auto stopping
const managedAgents: { [name: string]: Agent } = {};

// Active state for auto restarts
let active: boolean = false;
const is_active = (): boolean => active;

/**
 * Start agent provided in parameter generator
 * @param { AgentGenerator } agentGenerator
 * @returns { Promise<Agent> }
 */
const startAgent = async (config: AgentConfig): Promise<void> => {
  if (Object.keys(managedAgents).includes(config.name)) delete managedAgents[config.name];

  const restartPolicy: AgentRestartPolicy = {
    type: 'exponential',
    maxAttempts: 20,
    attempts: 0,
    connected: false,
  };

  let connected = false;
  while (!connected && restartPolicy.attempts < restartPolicy.maxAttempts && active) {
    // eslint-disable-next-line no-await-in-loop
    await wait(2 ** restartPolicy.attempts * 5000);
    try {
      const onClose = () => {
        delete managedAgents[config.name];
        if (is_active()) {
          logger.info(`Agent ${config.name} closed; restarting...`);
          startAgent(config);
        } else {
          logger.info(`Agent ${config.name} closed`);
        }
      };

      // eslint-disable-next-line no-await-in-loop
      const managedAgent: Agent = await config.generator({ onClose });
      connected = true;
      managedAgents[config.name] = managedAgent;
    } catch (err) {
      logger.info(
        `Connection for ${config.name} failed... (Attempt ${restartPolicy.attempts}/${
          restartPolicy.maxAttempts
        }) Retrying in ${2 ** restartPolicy.attempts * 5000} seconds.`,
      );
      logger.debug(`Connection for ${config.name} failed due to error`, { error: err });
      restartPolicy.attempts += 1;
    }
  }
  if (connected) logger.debug(`Agent ${config.name} has established connection`);
  if (restartPolicy.attempts >= restartPolicy.maxAttempts)
    logger.error(`Agent ${config.name} exceeded the maximum amount of retries`);
};

/**
 * Start agents provided in parameters or default configuration
 * @param {AgentGenerator[]} agentGeneratorsArg <optional> specify agent generators to start
 * @returns { Promise<Agent> }
 */
export const startAgents = (configs: AgentConfig[] = DEFAULT_AGENT_CONFIGS): Promise<void> => {
  active = true;
  const agentPromises = configs.map(startAgent);
  return Promise.all(agentPromises).then((agents) => {
    logger.info(`Started ${agents.length} agents`);
  });
};

export const startCryptoAgents = (): Promise<void> => {
  logger.info('Starting crypto agents');
  active = true;
  return startAgents([COINBASE_AGENT_CONFIG, BINANCE_AGENT_CONFIG]);
};

export const startTwitterAgent = (): Promise<void> => {
  logger.info('Starting twitter agent');
  active = true;
  return startAgents([TWITTER_FILTER_AGENT_CONFIG, TWITTER_SAMPLE_AGENT_CONFIG]);
};

export const stopAgents = (): Promise<void> => {
  logger.info(`Stopping ${Object.keys(managedAgents).length} active agents`);
  active = false;
  return Promise.all(
    Object.entries(managedAgents).map(([name, agent]) =>
      agent.disconnect().then(() => {
        logger.info(`Stopped ${name} agent`);
        delete managedAgents[name];
      }),
    ),
  ).then(() => logger.info('Stopped all agents'));
};

interface AgentRestartPolicy {
  type: 'exponential';
  attempts: number;
  maxAttempts: number;
  connected: boolean;
}

interface AgentConfig<T = any, U = Agent> {
  name: string;
  generator: AgentGenerator<T, U>;
}
