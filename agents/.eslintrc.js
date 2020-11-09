module.exports = {
  extends: ['plugin:jest/recommended', 'airbnb-typescript/base', 'prettier'],
  parser: '@typescript-eslint/parser',
  parserOptions: {
    project: './tsconfig.json',
    include: './src/**/*.ts',
  },
  plugins: ['@typescript-eslint', 'jest'],
  rules: {
    'max-classes-per-file': ['off'],
    'import/extensions': ['off'],
    'import/no-named-as-default': ['off'],
    'import/prefer-default-export': ['warn'],
    'no-underscore-dangle': ['off'],
    camelcase: ['off'],
    '@typescript-eslint/naming-convention': ['off'],
    'max-len': ['warn', 120],
    'no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
    '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
    // 'import-nounresolved': ['off'],
    'import/no-extraneous-dependencies': ['error', { devDependencies: ['src/**/*test.ts'] }],
  },
  settings: {
    "import/parsers": {
      "@typescript-eslint/parser": [".ts", ".tsx"]
    },
    'import/resolver': {
      node: {
        paths: ['src', 'node_modules'],
        extensions: ['.js', '.ts'],
        moduleDirectory: ['node_modules', 'src'],
      },
    },
  },
};
