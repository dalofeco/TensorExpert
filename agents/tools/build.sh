#!/bin/sh

# Get mode argument
mode=$1

# Install build node modules
NODE_ENV=development yarn install

if [ $mode = "development" ]; then
    # Run development build
    yarn development

else
    # Run production build
    yarn production
    
    # Remove build node modules and install production only
    rm -rf node_modules
    NODE_ENV=production yarn install
fi