# Azure Setup Guide

This guide is for running `azure_app.py` and `upload.py` against **your own Azure subscription**. The public `app.py` demo does not need Azure.

## Prerequisites

- Python 3.12
- Git
- Azure CLI
- Azure subscription
- StorageV2 account with hierarchical namespace enabled
- Local source datasets expected by the upload pipeline

## 1. Create Azure resources

Create a resource group and a StorageV2 account in the Azure portal or with Azure CLI. Choose a globally unique storage account name and enable hierarchical namespace during account creation.

Example resource names in this repository's historical practical are documentation only. Create and use your own names.

The implementation expects:
- Blob containers: `lake`, `images`
- Table: `DeliveryZones`
- Azure Files share: `warehouse` (create/configure separately if required by your practical)

## 2. Configure local environment

From the repository root:

```powershell
Copy-Item .env.example .env
notepad .env
```

Set:

```env
AZURE_STORAGE_ACCOUNT=your_storage_account_name
SOURCE_DIR=../shopnest-data-shapes/data/raw
AZURE_STORAGE_CONNECTION_STRING=
```

Use your own account name. Keep the connection string blank when authenticating with Azure CLI / Microsoft Entra ID. Never commit `.env`.

## 3. Install Azure dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-azure.txt
```

## 4. Authenticate

```powershell
az login
az account show
az account set --subscription "<YOUR_SUBSCRIPTION_ID>"
```

`DefaultAzureCredential` in `locker.py` can use the Azure CLI login for local development.

## 5. Assign data-plane roles

Evaluate and assign:
- `Storage Blob Data Contributor` for Blob/Data Lake upload and data operations.
- `Storage Table Data Contributor` for Table Storage record operations.

Use the narrowest suitable scope. Azure Files permissions may require separate configuration. Management-plane roles alone do not necessarily grant data-plane access.

## 6. Upload data

Update `SOURCE_DIR` in `.env`, verify the directory contains the expected source datasets, then run:

```powershell
python upload.py
```

This command writes to your Azure Storage account. Verify the target account before running.

## 7. Run the Azure dashboard

```powershell
python -m streamlit run azure_app.py
```

## 8. Lifecycle policy caution

Review `lifecycle.json` before applying it. The historical demonstration used Cool after 60 days, Archive after 180 days, and Delete after 2555 days. The delete action is destructive; do not apply it to important data without reviewing the policy scope and retention needs.

## 9. Cleanup

List the resources in the project resource group and verify the subscription and resource names before deletion. Delete only resources created for this exercise and only after retaining any data you need. Previously accrued charges may still appear after deletion.
