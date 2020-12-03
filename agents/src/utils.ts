import fs from 'fs';
import { WinstonModuleLog } from './config/winston';

const logger = WinstonModuleLog('utils');

// eslint-disable-next-line import/prefer-default-export
export const mkdirp = (path: string): Promise<void> =>
  new Promise((resolve, reject) => {
    if (fs.existsSync(path)) resolve();
    else
      fs.mkdir(path, { recursive: true }, (err) => {
        if (err) reject(err);
        else resolve();
      });
  });

export const mkdir = (path: string): Promise<void> =>
  new Promise((resolve, reject) => {
    fs.mkdir(path, (err) => {
      if (err) reject(err);
      else resolve();
    });
  });

export const dirExists = (path: fs.PathLike, mode?: number): Promise<boolean> =>
  new Promise((resolve) => {
    return fs.access(path, mode, (err) => {
      if (err) resolve(false);
      else resolve(true);
    });
  });

export const retryTask = (
  taskName: string,
  task: () => Promise<any>,
  attempts: number,
  base_timeout: number,
  _attempt = 1,
): Promise<void> =>
  new Promise((resolve, reject) => {
    if (_attempt >= attempts) reject(new Error(`Task ${taskName} failed ${_attempt} times`));
    else {
      setTimeout(() => {
        try {
          task().then(resolve);
        } catch (err) {
          logger.warning(`Task ${taskName} failed; retrying in ${(base_timeout * (_attempt + 1) ** 2) / 1000}s`);
          retryTask(taskName, task, attempts, _attempt).then(resolve).catch(reject);
        }
      }, base_timeout * _attempt ** 2);
    }
  });

export const retryTasks = async (
  taskName: string,
  tasks: (() => Promise<any>)[],
  attempts: number,
  base_timeout: number,
  _attempt = 1,
): Promise<void> => {
  for (let i = 0; i < tasks.length; i += 1) {
    try {
      // eslint-disable-next-line no-await-in-loop
      await retryTask(taskName, tasks[i], attempts, base_timeout);
    } catch (err) {
      logger.error(`Task ${taskName} failed; no longer trying again.`);
    }
  }
};

export const wait = (ms: number): Promise<void> =>
  new Promise((resolve) => {
    setTimeout(resolve, ms);
  });
