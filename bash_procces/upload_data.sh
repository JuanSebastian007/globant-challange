#!/bin/bash

# Verificar que el endpoint fue proporcionado
if [ -z "$1" ]; then
    echo "Error: Debes proporcionar el endpoint como argumento"
    echo "Uso: ./upload_data.sh <endpoint>"
    exit 1
fi

ENDPOINT="$1"

curl -F "file=@data/hired_employees.csv" -F "table_name=employees" "$ENDPOINT/upload_csv"
curl -F "file=@data/jobs.csv" -F "table_name=jobs" "$ENDPOINT/upload_csv"
curl -F "file=@data/departments.csv" -F "table_name=departments" "$ENDPOINT/upload_csv"
