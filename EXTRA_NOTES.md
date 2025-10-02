Detalles importantes y decisiones de arquitectura:

Frontend:
- Uso de MSW: ideal para pruebas y desarrollo offline. No llevar a produccion.
- Cookies: por simplicidad guardo token y expiracion en cookies accesibles por JS. En produccion se debe usar cookie HttpOnly + refresh server-side.
- Middleware Next.js valida expiracion via cookie 'auth_expires'. Si expiro, redirecciona a /login.
- Las llamadas a /users/* desde el cliente envian Authorization Bearer token.

Backend (Lambda):
- Diseño pensado para VPC con endpoints S3/Dynamo. No se hace llamada saliente a internet.
- DynamoDB: en un diseño real convendria un esquema con PK user_id y sort key document_type#uploaded_at para queries eficientes. Aqui se usa ejemplo simple para pruebas con moto.
- Manejo de errores: boto3 ClientError/BotoCoreError se capturan y retornan 500.
- Pruebas: moto mocks S3 y Dynamo. Se simula error en S3 parcheando put_object.

Como empaquetar:
- Zip la raiz con ambas carpetas frontend y backend. Cada parte tiene su README con pasos para ejecutar.
