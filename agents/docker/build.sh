#!/bin/sh

# Get mode argument
mode=$1

if [[ $mode = "development" ]]; then
    yarn development
else
    yarn production
fi