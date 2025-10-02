# Backend - Lambda (Python 3.11) - Manejo de documentos

Estructura:
- lambda_function.py  -> handler principal (routeo simple)
- requirements.txt    -> dependencias
- tests/test_handler.py -> pruebas con pytest y moto

Requisitos:
- Python 3.11
- pip install -r requirements.txt
- pytest

Como ejecutar pruebas localmente:
1. cd backend/lambdas
2. python -m venv .venv
3. source .venv/bin/activate  (o .\.venv\Scripts\activate en Windows)
4. pip install -r requirements.txt
5. pytest -q

Notas de infraestructura:
- Codigo diseñado para operar dentro de VPC usando endpoints S3 y DynamoDB (no requieren NAT).
- En pruebas se usa moto para simular S3 y DynamoDB.
