/* eslint-disable jest/no-jest-import */
/* eslint-disable no-console */
// eslint-disable-next-line import/no-extraneous-dependencies
const jest = require('jest');
const jestConfig = require('../jest.config.js');

const MODES = ['dev', 'watch', 'report'];
jestConfig.testRegex = '__tests__/.*/*.test.ts';

// Define override args
let projectOverride;
let mode;

// Parse jest and override args
const args = [];
for (let i = 2; i < process.argv.length; i+=1) {
  const arg = process.argv[i];
  if (arg.length > 2 && arg.substr(0, 2) === '--')
    args.push(arg);
  else if (!mode && MODES.includes(arg)) {
    mode = arg;
  } else if (!projectOverride) projectOverride = arg;
  else console.warn(`Unrecognized argument: ${arg}`);
}


// run sequentially
// args.push('--runInBand'); 

// if (mode === 'unit') {
//   jestConfig.testRegex = '__test__/.*/*.unit.test.ts';
// } else if (mode === 'integration') {
//   jestConfig.testRegex = '__test__/.*/*.integration.test.ts';

// Switch based on mode
if (!mode) {
  args.push('--silent');
} else if (mode === 'dev') {
  args.push('--verbose');
} else if (mode === 'watch') {
  args.push('--watch');
} else if (mode === 'report') {
  args.push('--ci');
  args.push('--reporters=default');
  args.push('--reporters=jest-junit');
} else {
  console.error(`Unrecognized mode: ${mode}`);
}

// args.push('--forceExit'); // to force redis client to close
if (projectOverride) args.push(projectOverride);
jest
  .run(args)
  .then(() => undefined)
  .catch(console.error);
