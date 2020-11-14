import fs from 'fs';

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
