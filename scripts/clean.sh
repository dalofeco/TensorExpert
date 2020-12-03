#!/bin/bash

for filename in *.ndjson.gz; do
    newfilename=${filename/.*/}.ndjson
    zcat $filename > clean/$newfilename
    if [ $? != 0 ]; then
        sed -i '$ d' clean/$newfilename
	echo "Cleaned $newfilename last line"
    fi
done;

