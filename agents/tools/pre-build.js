/* eslint-disable no-console */
const path = require('path');
const rimraf = require('rimraf');

const distDir = path.resolve(process.cwd(), 'dist');
rimraf(distDir, (err) => {
  if (!err) console.log('Cleared previous build files');
  else {
    console.error('Failed to clean previous build files', err);
    process.exit(1);
  }
});
