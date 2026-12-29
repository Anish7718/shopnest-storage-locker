# ShopNest Storage Locker

A practical Python project demonstrating Microsoft Azure Storage services for e-commerce data. The repository contains **two separate run modes**:

1. **Public Demo (`app.py`)** â€” an offline Streamlit showcase using sample data. It does not connect to or modify Azure.
2. **Azure Implementation (`azure_app.py`)** â€” the original Azure-connected application. Run it with your own Azure subscription, Storage Account, permissions, and local configuration.

> The public demo is intentionally disconnected from Azure. Historical Azure test results below describe the original hands-on implementation, not a live connection from the public demo.

## Public demo

- GitHub: https://github.com/Anish7718/shopnest-storage-locker
- Streamlit demo: Deploy this repository using Streamlit Community Cloud, selecting branch `main` and main file `app.py`. Add the deployed URL here after deployment.

### Run the public demo locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

The public demo uses sample data and does not require Azure credentials or Streamlit secrets.

## Azure implementation

### Features demonstrated

- Azure Blob Storage containers: `lake` and `images`.
- Azure Data Lake Storage Gen2 hierarchical namespace and date-partitioned order paths.
- Hot, Cool, and Archive access-tier planning and tier operations.
- Short-lived, read-only User Delegation SAS link generation.
- Azure Table Storage delivery-zone records and lookups.
- Hierarchical directory rename operations.
- Azure Files `warehouse` share as part of the documented practical environment.

The Azure-connected app and upload pipeline are intended for a developer's own Azure environment. They are not used by the public demo.

### Prerequisites

- Python 3.12
- Git
- Azure CLI
- An Azure subscription
- A StorageV2 account with hierarchical namespace enabled (ADLS Gen2)
- Appropriate data-plane RBAC permissions for the signed-in identity
- A local ShopNest source-data directory containing the expected project datasets

### Install and configure

```powershell
git clone https://github.com/Anish7718/shopnest-storage-locker.git
cd shopnest-storage-locker

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements-azure.txt

Copy-Item .env.example .env
notepad .env
```

Set your own values in `.env`:

```env
AZURE_STORAGE_ACCOUNT=your_storage_account_name
SOURCE_DIR=../shopnest-data-shapes/data/raw
AZURE_STORAGE_CONNECTION_STRING=
```

Use the Storage Account **name**, not its URL. Keep the connection-string value blank when using Microsoft Entra ID / Azure CLI authentication. Never commit `.env`, account keys, SAS tokens, or connection strings.

### Authenticate and select your subscription

```powershell
az login
az account show
az account set --subscription "<YOUR_SUBSCRIPTION_ID>"
```

Assign the signed-in identity only the permissions required by the operations you intend to run. The application uses `DefaultAzureCredential`; Azure CLI authentication is suitable for local development.

Typical data-plane roles to evaluate:
- `Storage Blob Data Contributor` for blob upload, read, tier, and directory operations.
- `Storage Table Data Contributor` for delivery-zone table operations.

Assign roles at the narrowest suitable scope. Azure Files SMB access may require separate share-level configuration and is not automatically granted by the Blob/Table roles above.

### Upload the sample data

Check and update `SOURCE_DIR` in `.env` before running:

```powershell
python upload.py
```

This script uploads the configured source data and loads delivery-zone records. It performs writes in your Azure account. Review the source directory and target account before running.

### Run the Azure-connected dashboard

```powershell
python -m streamlit run azure_app.py
```

### Azure resources and configuration

Create your own resource group and Storage Account. Use a globally unique storage account name. Enable hierarchical namespace at Storage Account creation if you need ADLS Gen2 directory semantics; this setting should not be treated as a casual after-creation toggle.

The original practical environment used Central India, Standard LRS, StorageV2, HNS enabled, containers `lake` and `images`, table `DeliveryZones`, and file share `warehouse`. These are reference settings only; do not use another person's resource names.

### Lifecycle policy

`lifecycle.json` is a sample lifecycle policy artifact. Review its account-specific scope and rules before applying it to your own account. The documented practical thresholds were:
- Cool after 60 days
- Archive after 180 days
- Delete after 2555 days

Lifecycle policies can delete data. Do not apply the delete rule to production or valuable data without reviewing the scope and retention requirements.

## Architecture

```text
Local source datasets
        |
        v
   upload.py / locker.py
        |
        v
 Azure Storage Account (your account)
   |          |           |
   v          v           v
 Blob/ADLS  Table       Azure Files
 lake       DeliveryZones warehouse
 images
        |
        v
 azure_app.py (Azure-connected dashboard)
```

`app.py` is a separate offline sample-data showcase and does not use this Azure architecture at runtime.

## Repository structure

```text
shopnest-storage-locker/
â”œâ”€â”€ app.py                  # Public offline Streamlit demo
â”œâ”€â”€ azure_app.py            # Azure-connected Streamlit application
â”œâ”€â”€ locker.py               # Azure storage operations
â”œâ”€â”€ upload.py               # Source-data upload and table initialization
â”œâ”€â”€ lifecycle.json          # Example lifecycle policy
â”œâ”€â”€ requirements.txt        # Public demo dependencies
â”œâ”€â”€ requirements-azure.txt  # Azure implementation dependencies
â”œâ”€â”€ .env.example            # Safe configuration template
â””â”€â”€ docs/
    â”œâ”€â”€ architecture.md
    â”œâ”€â”€ azure-setup.md
    â””â”€â”€ testing.md
```

## Security notes

- Do not commit `.env`, Azure account keys, connection strings, client secrets, or SAS URLs.
- Keep Blob containers private unless you have a reviewed reason to change access.
- Prefer Microsoft Entra ID and least-privilege RBAC over long-lived account keys.
- Treat SAS URLs as bearer credentials: anyone possessing a valid URL may use its granted permissions until expiry or revocation.
- The public demo does not require Azure secrets.

## Historical practical verification

The original Azure practical run recorded the following results. These are historical results from the author's Azure environment and are not a guarantee for a new deployment:

| Practical | Recorded result |
|---|---|
| Lake container | 25 files |
| Images container | 20 files |
| Delivery Zones | 20 records |
| SAS sharing | Product image opened successfully |
| HNS rename | Directory rename and restoration tested |
| Azure Files | `warehouse` share and sample file created |

## Troubleshooting

- **Azure authentication failed:** run `az login`, check `az account show`, and confirm the correct subscription.
- **AuthorizationPermissionMismatch:** verify the required data-plane RBAC role and allow time for role assignment propagation.
- **ResourceNotFound:** confirm the Storage Account, containers, and table exist in your own subscription.
- **Source directory missing:** correct `SOURCE_DIR` in `.env`; resolve relative paths from the project location.
- **Public demo dependency issue:** install `requirements.txt` in a clean virtual environment.
- **Azure app dependency issue:** install `requirements-azure.txt`, not just `requirements.txt`.

## Cleanup

When finished testing, review the resource group and all resources in your own subscription. Delete only resources created for this project and only after confirming that no data needs to be retained. Azure deletion is destructive; previously accrued charges may still appear after deletion.

## Author

**Anish Kumar**
MCA â€” Artificial Intelligence & Machine Learning, Chandigarh University
GitHub: https://github.com/Anish7718
