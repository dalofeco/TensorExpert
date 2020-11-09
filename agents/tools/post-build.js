/* eslint-disable no-console */
// const path = require('path');
// const ncp = require('ncp');

// const recursiveCopy = require('./recursive-copy');

// const rootPath = process.cwd();
// const srcPath = path.resolve(rootPath, 'src');
// const distPath = path.resolve(rootPath, 'dist');

// const schemaSrc = path.resolve(srcPath, 'schema/');
// const schemaDest = path.resolve(distPath, 'schema/');
// const schemaFilter = /^.*\.graphql$/;

// recursiveCopy(schemaSrc, schemaDest, schemaFilter);
// console.log('GraphQL schema added to build');

// const resSrc = path.resolve(srcPath, 'resources');
// const resDest = path.resolve(distPath, 'resources');
// ncp(resSrc, resDest, (err) => {
//   if (!err) console.log('Resources added to build');
//   else {
//     console.error('Failed to add resources to build', err);
//     process.exit(1);
//   }
// });
