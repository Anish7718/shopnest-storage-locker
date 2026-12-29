import streamlit as st
import pandas as pd
import locker

from datetime import date
from pathlib import Path

st.set_page_config(
    page_title="ShopNest Storage Locker",
    page_icon="🗄️",
    layout="wide",
)

st.title("🗄️ ShopNest Storage Locker")
st.caption("Azure Blob Storage | Data Lake | SAS | Table Storage | Azure Files")

# Public deployment safety: keep all Azure write actions disabled.
DEMO_MODE = True

if DEMO_MODE:
    st.info(
        "🌐 Public Read-only Demo Mode: browsing, previews and read queries are enabled. "
        "Uploads, tier changes, table writes and folder renames are disabled."
    )

# --------------------------------------------------
# AZURE CONNECTION
# --------------------------------------------------

@st.cache_resource
def initialize_azure():
    settings = locker.get_settings()
    blob_service, table_service = locker.clients(settings)
    return settings, blob_service, table_service


try:
    settings, blobs, tables = initialize_azure()

    lake = blobs.get_container_client("lake")
    images = blobs.get_container_client("images")

except Exception as e:
    st.error("Azure connection failed.")
    st.exception(e)
    st.info(
        "Check Azure CLI login, .env configuration, "
        "RBAC permissions and storage account availability."
    )
    st.stop()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.header("☁️ Azure Connection")
    st.success("Connected")

    st.write("**Storage Account**")
    st.code(settings["account"])

    st.write("**Resource Group**")
    st.code("rg-rrdata-shopnest")

    st.write("**Containers**")
    st.write("📁 lake")
    st.write("📁 images")

    st.divider()
    st.caption("ShopNest Storage Locker — M4")


# --------------------------------------------------
# FIVE MAIN TABS
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📤 Upload & Browse",
    "🌡️ Access Tiers",
    "🔗 Share a File",
    "📍 Delivery Zones",
    "📂 Flat vs Hierarchical",
])


# ==================================================
# TAB 1: UPLOAD AND BROWSE
# ==================================================

with tab1:

    st.header("Upload & Browse Storage")
    st.write(
        "Upload ShopNest raw data into Azure Blob Storage "
        "and explore its Data Lake folder structure."
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🚀 Upload All Project Data", type="primary", disabled=DEMO_MODE):
            with st.spinner("Uploading files to Azure..."):
                try:
                    results = locker.upload_all(
                        blobs,
                        settings["source"]
                    )

                    st.session_state["upload_results"] = results
                    st.success(
                        f"Successfully uploaded {len(results)} files."
                    )

                except Exception as e:
                    st.error("Upload failed.")
                    st.exception(e)

    with col2:
        if st.button("🔄 Refresh Storage"):
            st.rerun()

    results = st.session_state.get("upload_results", [])

    if results:
        st.subheader("Latest Upload Results")
        st.dataframe(
            pd.DataFrame(results),
            use_container_width=True,
            hide_index=True,
        )

    st.divider()

    st.subheader("Storage Browser")

    selected_container = st.selectbox(
        "Select Container",
        ["lake", "images"],
    )

    try:
        files = locker.list_blobs(
            blobs,
            selected_container
        )

        if files:
            st.metric("Total Files", len(files))

            st.dataframe(
                pd.DataFrame(files),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No files found in this container.")

        with st.expander("📂 Explore Folder Structure"):
            tree = locker.folder_tree(
                blobs,
                selected_container
            )

            st.code(
                "\n".join(tree) if tree else "No folders found."
            )

    except Exception as e:
        st.error("Unable to browse storage.")
        st.exception(e)


# ==================================================
# TAB 2: ACCESS TIERS
# ==================================================

with tab2:

    st.header("🌡️ Azure Blob Access Tiers")

    st.write(
        "Demonstrate Hot, Cool and Archive storage tiers "
        "using the age of monthly order partitions."
    )

    st.info(
        "Simulation date is set to 14 December 2026, "
        "as specified in the project exercise. "
        "Applying the rule changes actual Azure blob tiers."
    )

    simulation_date = st.date_input(
        "Simulation Date",
        value=date(2026, 12, 14),
    )

    st.markdown("""
    | Data Age | Target Tier |
    |---|---|
    | Current and previous month | 🔥 Hot |
    | 2–5 months old | ❄️ Cool |
    | More than 5 months old | 🧊 Archive |
    """)

    if st.button("⚙️ Preview Tier Plan"):

        try:
            files = locker.list_blobs(
                blobs,
                "lake",
                prefix="bronze/shopnest/orders/"
            )

            preview = []

            for file in files:
                target = locker.tier_plan(
                    file["blob"],
                    simulation_date
                )

                preview.append({
                    "Blob": file["blob"],
                    "Current Tier": file["tier"],
                    "Target Tier": target,
                })

            if preview:
                st.dataframe(
                    pd.DataFrame(preview),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.warning("No order partitions found.")

        except Exception as e:
            st.error("Unable to generate tier preview.")
            st.exception(e)

    st.divider()

    st.warning(
        "Apply Tiering performs real changes to Azure Storage. "
        "Archive blobs become offline and require rehydration "
        "before normal reading."
    )

    confirm_tiering = st.checkbox(
        "I understand that this changes actual Azure blob tiers."
    )

    if st.button("🚀 Apply Tiering Rule", disabled=DEMO_MODE):

        if not confirm_tiering:
            st.warning("Please confirm before applying the rule.")

        else:
            try:
                with st.spinner("Applying storage tiers..."):
                    changes = locker.apply_tiering(
                        blobs,
                        simulation_date
                    )

                if changes:
                    st.success(
                        f"{len(changes)} blob tier changes completed."
                    )

                    st.dataframe(
                        pd.DataFrame(changes),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info("All blobs already have their target tiers.")

            except Exception as e:
                st.error("Tiering operation failed.")
                st.exception(e)


# ==================================================
# TAB 3: SECURE FILE SHARING WITH SAS
# ==================================================

with tab3:

    st.header("🔗 Secure File Sharing with SAS")

    st.write(
        "Generate a temporary, read-only link "
        "for one selected Azure Blob."
    )

    container_name = st.selectbox(
        "Select Container",
        ["lake", "images"],
        key="sas_container",
    )

    try:
        available_files = locker.list_blobs(
            blobs,
            container_name
        )

        file_names = [
            item["blob"] for item in available_files
        ]

        if not file_names:
            st.info("Upload files before generating a SAS link.")

        else:
            selected_file = st.selectbox(
                "Select File",
                file_names,
            )

            expiry_minutes = st.slider(
                "Link Expiry (minutes)",
                min_value=5,
                max_value=120,
                value=30,
                step=5,
            )

            if st.button("🔐 Generate Read-only SAS Link"):

                try:
                    link = locker.share_link(
                        blobs,
                        settings,
                        container_name,
                        selected_file,
                        expiry_minutes,
                    )

                    st.session_state["sas_link"] = link

                    st.success("Temporary SAS link generated.")

                except Exception as e:
                    st.error("SAS generation failed.")
                    st.exception(e)

            if st.session_state.get("sas_link"):
                st.text_input(
                    "Temporary SAS URL",
                    value=st.session_state["sas_link"],
                )

                st.warning(
                    "Security: SAS URL is a bearer token. "
                    "Anyone possessing it can access the selected "
                    "file until expiry. Do not publish it or commit it "
                    "to GitHub."
                )

    except Exception as e:
        st.error("Unable to retrieve files.")
        st.exception(e)


# ==================================================
# TAB 4: AZURE TABLE STORAGE
# ==================================================

with tab4:

    st.header("📍 ShopNest Delivery Zones")

    st.write(
        "Explore Azure Table Storage using PartitionKey "
        "and RowKey queries."
    )

    if st.button("📥 Load Delivery Zones", disabled=DEMO_MODE):

        try:
            with st.spinner("Loading delivery zones..."):
                count = locker.load_zones(tables)

            st.success(
                f"{count} delivery zones loaded successfully."
            )

        except Exception as e:
            st.error("Unable to load delivery zones.")
            st.exception(e)

    st.divider()

    st.subheader("1. Point Lookup")

    zone_states = sorted({
        row[0] for row in locker.ZONES
    })

    selected_state = st.selectbox(
        "State",
        zone_states,
    )

    pincode = st.text_input(
        "Pincode",
        value="201301",
        max_chars=6,
    )

    if st.button("🔎 Find Delivery Zone"):

        try:
            result, elapsed = locker.zone_point_lookup(
                tables,
                selected_state,
                pincode,
            )

            if result:
                st.success("Delivery zone found.")

                st.json({
                    "PartitionKey": result.get("PartitionKey"),
                    "RowKey": result.get("RowKey"),
                    "City": result.get("City"),
                    "DeliveryDays": result.get("DeliveryDays"),
                    "CashOnDelivery": result.get("CashOnDelivery"),
                })

                st.metric("Query Time", f"{elapsed:.2f} ms")

            else:
                st.warning("No matching delivery zone found.")

        except Exception as e:
            st.error("Point lookup failed.")
            st.exception(e)

    st.divider()

    st.subheader("2. Query All Zones in a State")

    if st.button("📋 Get State Zones"):

        try:
            result, elapsed = locker.zones_in_state(
                tables,
                selected_state
            )

            if result:
                st.dataframe(
                    pd.DataFrame(result),
                    use_container_width=True,
                    hide_index=True,
                )

            else:
                st.info("No zones found.")

            st.metric("Query Time", f"{elapsed:.2f} ms")

        except Exception as e:
            st.error("State query failed.")
            st.exception(e)

    st.divider()

    st.subheader("3. Zones Without Cash on Delivery")

    if st.button("🚫 Find Non-COD Zones"):

        try:
            result, elapsed = locker.zones_without_cod(tables)

            if result:
                st.dataframe(
                    pd.DataFrame(result),
                    use_container_width=True,
                    hide_index=True,
                )

            else:
                st.info("No matching zones found.")

            st.metric("Query Time", f"{elapsed:.2f} ms")

        except Exception as e:
            st.error("Non-COD query failed.")
            st.exception(e)


# ==================================================
# TAB 5: FLAT VS HIERARCHICAL NAMESPACE
# ==================================================

with tab5:

    st.header("📂 Flat vs Hierarchical Namespace")

    st.write(
        "Compare folder renaming in flat Blob Storage "
        "and hierarchical Data Lake Storage."
    )

    try:
        info = locker.account_info(blobs)

        col1, col2, col3 = st.columns(3)

        col1.metric("Storage SKU", info["sku"] or "N/A")
        col2.metric("Account Kind", info["kind"] or "N/A")
        col3.metric(
            "Hierarchical Namespace",
            "Enabled" if info["hierarchical_namespace"] else "Disabled"
        )

    except Exception as e:
        st.error("Unable to retrieve account information.")
        st.exception(e)

    st.divider()

    st.subheader("Folder Rename Demonstration")

    old_folder = "bronze/shopnest/reviews"
    new_folder = "bronze/shopnest/customer_reviews"

    st.write("Original folder:")
    st.code(old_folder)

    st.write("New folder:")
    st.code(new_folder)

    st.info(
        "With Hierarchical Namespace enabled, directory rename "
        "is a single namespace operation. Flat namespace requires "
        "copy and delete operations."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button("➡️ Rename Reviews Folder", disabled=DEMO_MODE):

            try:
                result = locker.rename_folder(
                    blobs,
                    settings,
                    old_folder,
                    new_folder,
                )

                st.session_state["rename_result"] = result
                st.success("Folder rename completed.")

            except Exception as e:
                st.error("Folder rename failed.")
                st.exception(e)

    with col2:

        if st.button("↩️ Restore Original Folder", disabled=DEMO_MODE):

            try:
                result = locker.rename_folder(
                    blobs,
                    settings,
                    new_folder,
                    old_folder,
                )

                st.session_state["rename_result"] = result
                st.success("Original folder restored.")

            except Exception as e:
                st.error("Folder restoration failed.")
                st.exception(e)

    result = st.session_state.get("rename_result")

    if result:
        st.subheader("Latest Rename Operation")

        st.json(result)

        st.metric(
            "Operation Time",
            f"{result['ms']:.2f} ms"
        )

        st.metric(
            "Operations",
            result["operations"]
        )

        st.caption(
            f"Namespace: {result['namespace']}"
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "ShopNest Storage Locker | M4 Data Engineering Project | "
    "Powered by Microsoft Azure"
)
