const path = require('path');
const fs = require('fs');

const recursiveCopy = (src, dest, filter = undefined) => {
  const fileNames = fs.readdirSync(src);
  const files = fileNames.map((file) => ({
    file,
    stats: fs.statSync(path.join(src, file)),
  }));

  files.forEach((file) => {
    if (file.stats.isFile() && (!filter || filter.test(file.file)))
      fs.copyFileSync(path.join(src, file.file), path.join(dest, file.file));
    else if (file.stats.isDirectory()) recursiveCopy(path.join(src, file), path.join(dest, file), filter);
  });
};

module.exports = recursiveCopy;
