import { CryptoAgent } from './crypto/agent';
import coinbaseAgent from './crypto/coinbase';
import binanceAgent from './crypto/binance';

const cryptoAgents: CryptoAgent[] = [];

export const start = async () => {
  const agentPromises = [coinbaseAgent, binanceAgent].map((agent) => agent());
  return Promise.all(agentPromises).then((agents) => {
    agents.forEach((agent) => cryptoAgents.push(agent));
  });
};

export const stop = () => {
  return Promise.all(cryptoAgents.map((agent) => agent.disconnect()));
};
