# Azure Setup Guide - ShopNest Storage Locker

## Prerequisites
- Python 3.12
- Git
- VS Code
- Azure CLI

## Authentication
Run az login and az account show.

## Azure Resources
Resource Group: rg-rrdata-shopnest
Storage Account: strrdatashopnestanish
Region: Central India
SKU: Standard_LRS
Hierarchical Namespace: Enabled

## Storage Services
- Blob Storage: lake and images containers
- Data Lake Gen2: hierarchical folder structure
- Table Storage: DeliveryZones table
- Azure Files: warehouse share

## Run Application
Activate the virtual environment, install requirements and run python -m streamlit run app.py.

## Security
Use Microsoft Entra ID, RBAC and short-lived read-only SAS links. Never commit .env.

## Cleanup
Delete temporary resources when the project demonstration is complete.
