# Testing and Validation

## Public offline demo

From the repository root, activate a clean Python 3.12 environment and install:

```powershell
pip install -r requirements.txt
python -m streamlit run app.py
```

Verify the five public demo tabs render and that the UI clearly identifies itself as an offline sample-data demo. No Azure credentials should be needed.

## Azure implementation

Install `requirements-azure.txt`, configure your own `.env`, authenticate with `az login`, and verify RBAC before running `upload.py` or `azure_app.py`.

Azure operations can create, update, tier, rename, or delete data. Test only in a dedicated development resource group with non-production data.

## Historical practical results

The original practical run recorded 25 lake files, 20 image files, and 20 delivery-zone records. These are historical observations, not automated test assertions.
