#!/bin/bash

cd "$(dirname "$0")"

echo "🏗️  Construyendo e iniciando contenedores..."
docker-compose -f docker/docker-compose.yml up -d --build

echo "⏳ Esperando 5 segundos..."
sleep 5

echo "🏥 Probando health check..."
curl -s http://localhost:8000/health && echo "" || echo "Error"

API_ENDPOINT="http://localhost:8000"
DATA_DIR="data"

echo "🚀 Subiendo archivos CSV..."
curl -F "file=@$DATA_DIR/hired_employees.csv" -F "table_name=employees" "$API_ENDPOINT/upload_csv"
echo ""
curl -F "file=@$DATA_DIR/jobs.csv" -F "table_name=jobs" "$API_ENDPOINT/upload_csv"
echo ""
curl -F "file=@$DATA_DIR/departments.csv" -F "table_name=departments" "$API_ENDPOINT/upload_csv"
echo ""

echo ""🚀 Probando metodos estadisticos....""
curl "$API_ENDPOINT/employees_by_quarter"
curl "$API_ENDPOINT/departments_above_avg"
