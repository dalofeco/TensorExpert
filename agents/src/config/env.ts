/**
 * env.ts by Dalofeco
 *
 * Contains all config for the environment
 */
import os from 'os';
import path from 'path';

export const production = process.env.NODE_ENV === 'production';
export const development = ['development', 'test-development'].includes(process.env.NODE_ENV || '');
export const testing = ['test', 'test-development'].includes(process.env.NODE_ENV || '');

export const version = process.env.TE_VERSION || '0.0.3';

const production_path_config = {
  logs: process.env.TE_LOGS || '/var/log/tensorexpert/agents',
  data: process.env.TE_DATA || '/var/lib/tensorexpert',
  ndjson_data: process.env.TE_NDJSON_DATA || '/var/lib/tensorexpert/ndjson',
};

const tmp_dir = os.tmpdir();
const testing_path_config = {
  logs: path.join(tmp_dir, 'logs'),
  data: path.join(tmp_dir, 'tedata'),
  ndjson_data: path.join(tmp_dir, 'tedata', 'ndjson'),
};

export const path_config = testing ? testing_path_config : production_path_config;
