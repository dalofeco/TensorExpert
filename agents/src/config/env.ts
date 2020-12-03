/**
 * env.ts by Dalofeco
 *
 * Contains all config for the environment
 */
import os from 'os';

export const production = process.env.NODE_ENV === 'production';
export const development = ['development', 'test-development'].includes(process.env.NODE_ENV || '');
export const testing = ['test', 'test-development'].includes(process.env.NODE_ENV || '');

export const version = process.env.TE_VERSION || '0.0.3';

const production_path_config = {
  logs: process.env.TE_LOGS || '/var/log/tensorexpert/agents',
  data: process.env.TE_DATA || '/var/lib/tensorexpert',
  ndjson_data: process.env.TE_NDJSON_DATA || '/var/lib/tensorexpert/ndjson',
};

const testing_path_config = {
  logs: os.tmpdir(),
  data: os.tmpdir(),
  ndjson_data: os.tmpdir(),
};

export const path_config = testing ? testing_path_config : production_path_config;
