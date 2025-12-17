#!/bin/bash

# Verificar que el endpoint fue proporcionado
if [ -z "$1" ]; then
    echo "Error: Debes proporcionar el endpoint como argumento"
    echo "Uso: ./get_metrics.sh <endpoint>"
    exit 1
fi

ENDPOINT="$1"

curl  $ENDPOINT/employees_by_quarter
curl  $ENDPOINT/departments_above_avg