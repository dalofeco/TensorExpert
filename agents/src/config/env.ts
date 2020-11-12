/**
 * env.ts by Dalofeco
 *
 * Contains all config for the environment
 */

export const production = process.env.NODE_ENV === 'production';
export const development = process.env.NODE_ENV === 'development';
export const testing = process.env.NODE_ENV === 'test';

export const version = '0.0.1';

export const path_config = {
  logs: process.env.TE_LOGS || '',
  data: process.env.TE_DATA || '',
  ndjson_data: process.env.TE_NDJSON_DATA || '',
};
