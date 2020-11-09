module.exports = {
  roots: ['src'],
  transform: {
    '^.+\\.tsx?$': 'ts-jest',
  },
  testRegex: '__tests__/.*/*.test.ts',
  moduleFileExtensions: ['ts', 'tsx', 'js', 'jsx', 'json', 'node'],

  noStackTrace: false,
  testEnvironment: 'node',
  setupFiles: [`${__dirname}/src/config/env.ts`],
};
