# AGENTS.md

## Project Identity

Project: ShopNest Storage Locker

Category: Data Engineering / Cloud Storage

Purpose:
Demonstrate an e-commerce cloud storage architecture using Microsoft Azure Storage services and Python.

## Technology Stack

- Python 3.12
- Microsoft Azure
- Azure Blob Storage
- Azure Data Lake Storage Gen2
- Azure Table Storage
- Azure Files
- Azure Identity
- Azure Storage SDKs
- Streamlit
- Pandas

## Project Architecture

### app.py
Responsible for:
- Streamlit dashboard.
- Five interactive application tabs.
- User input and output presentation.
- Error handling.
- Azure operation visualization.

### locker.py
Responsible for:
- Azure authentication.
- Blob Storage operations.
- Data Lake operations.
- Upload planning.
- Access tier management.
- SAS generation.
- Table Storage queries.
- Directory rename operations.

### upload.py
Responsible for:
- Initial dataset upload.
- Storage container preparation.
- Delivery zone initialization.

### lifecycle.json
Contains Azure Storage lifecycle management rules.

### docs/
Contains project architecture, Azure configuration and testing documentation.

## Storage Conventions

Storage Account:
- Configured through AZURE_STORAGE_ACCOUNT.

Blob Containers:
- lake
- images

Data Lake Paths:
- bronze/shopnest/orders/
- bronze/shopnest/products/
- bronze/shopnest/reviews/

Table:
- DeliveryZones

File Share:
- warehouse

## Coding Standards

1. Follow Python PEP 8 conventions.
2. Use descriptive function and variable names.
3. Keep Azure business logic in locker.py.
4. Keep Streamlit interface code in app.py.
5. Avoid duplicating existing functionality.
6. Use appropriate exception handling.
7. Keep configuration environment-based.
8. Avoid unnecessary dependencies.
9. Preserve existing working features.
10. Document significant changes.

## Authentication and Security

1. Prefer Microsoft Entra ID authentication.
2. Use DefaultAzureCredential where appropriate.
3. Never hardcode storage account keys.
4. Never commit .env.
5. Never publish connection strings.
6. Never expose SAS tokens in logs or documentation.
7. Use read-only SAS permissions when possible.
8. Keep Blob containers private.
9. Follow least-privilege RBAC principles.

## Environment Variables

AZURE_STORAGE_ACCOUNT

SOURCE_DIR

AZURE_STORAGE_CONNECTION_STRING

The connection string is optional when using Entra ID authentication.

## Testing Requirements

Before completing code changes:

1. Compile Python modules.
2. Verify imports.
3. Test application startup.
4. Verify Azure authentication.
5. Test Blob Storage operations.
6. Test Table Storage queries.
7. Verify SAS permissions and expiry.
8. Test directory rename and restoration.
9. Check error handling.
10. Check that secrets are not exposed.

## Deployment Guidelines

- Keep deployment configuration separate from application logic.
- Never include .env in deployment repositories.
- Use environment secrets for deployment.
- Document Azure prerequisites.
- Provide a cleanup procedure for cloud resources.
- Clearly distinguish live Azure mode from demo mode.

## Documentation Guidelines

Update README.md and relevant docs whenever:
- Architecture changes.
- Dependencies change.
- Azure resources change.
- Authentication changes.
- Features are added or removed.
- Deployment instructions change.

## Git Guidelines

Never commit:
- .env
- .venv/
- __pycache__/
- SAS URLs
- Storage account keys
- Connection strings

Use meaningful commit messages.

## AI Agent Instructions

Before editing any existing module:

1. Inspect the current implementation.
2. Understand its dependencies.
3. Preserve existing functionality.
4. Avoid unnecessary rewrites.
5. Explain potentially destructive changes.
6. Never delete Azure resources without explicit user authorization.

