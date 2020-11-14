/**
 * env.ts by Dalofeco
 *
 * Contains all config for the environment
 */

export const production = process.env.NODE_ENV === 'production';
export const development = ['development', 'test-development'].includes(process.env.NODE_ENV || '');
export const testing = ['test', 'test-development'].includes(process.env.NODE_ENV || '');

export const version = '0.0.2';

export const path_config = {
  logs: process.env.TE_LOGS || '',
  data: process.env.TE_DATA || '',
  ndjson_data: process.env.TE_NDJSON_DATA || '',
};
