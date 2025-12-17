#!/bin/bash

set -e

cd "$path" || { echo "Failed to change directory"; exit 1; }

if [ -d "python" ]; then
    rm -rf python
fi

if [ -f "python.zip" ]; then
    rm python.zip
fi

if [ -f "driver-layer.zip" ]; then
    rm driver-layer.zip
fi

pip install --platform manylinux2014_x86_64 \
            --target=./python/lib/python3.13/site-packages \
            --implementation cp \
            --python-version 3.13 \
            --only-binary=:all: \
            --upgrade \
            -r requirements.txt || { echo "pip install failed"; exit 1; }

# rm -rf ./python/lib/python3.13/site-packages/*-info

if [ -d "python" ]; then
    if [ -d "driver" ]; then
        zip -r driver-layer.zip python driver/*
    elif [ -d "teradatasql" ]; then
        cp -r teradatasql ./python/lib/python3.13/site-packages/teradatasql
        zip -r python.zip python
    elif [ -d "ibm_db" ]; then
        zip -r python.zip python
    else
        zip -r python.zip python
    fi
else
    echo "Neither 'python' nor 'driver' folders were found."
    exit 1
fi

if [ -d "python" ]; then
    rm -rf python
fi

exit 0