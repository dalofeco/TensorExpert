#!/bin/bash

home_dir=$(pwd)

# Define function to clean the current directory
function clean_dir ()
{
	for filename in *.ndjson.gz; do
		newfilename=${filename/.*/}.ndjson
		echo "Decompressing $filename into $newfilename"
		zcat $filename > $newfilename
		if [ $? != 0 ]; then
			echo "Started cleaning $newfilename lastline"
			lines=$(( $(wc -l < $newfilename)-1 ))
			head -n $lines $newfilename > $newfilename.tmp && mv $newfilename.tmp $newfilename
			echo "Cleaned $newfilename last line"
		fi
		echo "Finished processing $filename into $newfilename"
	done
}

# Clean session files in current directory
for session in session-2*; do
	[ -d "$session" ] || break

	binance="$session/binance"
	coinbase="$session/coinbase"

	cd $coinbase/book
	clean_dir &
	cd ../ticker
	clean_dir &

	cd $home_dir
	cd $binance/ticker
	clean_dir &
	cd $home_dir
done
wait


