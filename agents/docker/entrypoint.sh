#!/bin/bash

set -e
mode=$1
args=${@:2}

if [ -z $mode ]; then
    >&2 echo "Must specify which mode to run tensorexpert with!"
    exit 1
fi

if [ $mode = "development" ]; then
    yarn watch

elif [ $mode = "production" ]; then
    yarn start

elif [ $mode = "test" ]; then
    yarn test $args
    
else
    echo "Unrecognized mode ${mode}"
    exit 1
fi
    