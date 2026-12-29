import streamlit as st
import pandas as pd
from datetime import date, timedelta

st.set_page_config(
    page_title="ShopNest Storage Locker | Public Demo",
    page_icon="🗄️",
    layout="wide",
)

st.title("🗄️ ShopNest Storage Locker")
st.caption("Public UI Demo | Azure Blob Storage • ADLS Gen2 • Table Storage • Azure Files")
st.info(
    "Public UI Demo — This showcase uses sample data only. "
    "It does not connect to or modify any live Azure Storage account."
)

# All data below is synthetic and exists only in this Streamlit process.
files = pd.DataFrame(
    [
        ("orders_2026-01.csv", "bronze/shopnest/orders/year=2026/month=01/", "CSV", 128.4, "Hot"),
        ("orders_2026-02.csv", "bronze/shopnest/orders/year=2026/month=02/", "CSV", 142.8, "Hot"),
        ("orders_2026-03.csv", "bronze/shopnest/orders/year=2026/month=03/", "CSV", 136.1, "Cool"),
        ("products.json", "bronze/shopnest/products/", "JSON", 18.6, "Hot"),
        ("reviews.txt", "bronze/shopnest/reviews/", "TXT", 42.3, "Cool"),
        ("warehouse-guide.txt", "warehouse/", "TXT", 7.2, "Archive"),
    ],
    columns=["File", "Path", "Format", "Size (KB)", "Access Tier"],
)

products = pd.DataFrame(
    [
        ("P1001", "Kitchen Storage Set", "Kitchen", 799),
        ("P1002", "Eco Cleaning Kit", "Cleaning", 499),
        ("P1003", "Cotton Bedsheet", "Bedroom", 1199),
        ("P1004", "Ceramic Dinner Set", "Dining", 1499),
        ("P1005", "Decorative Lamp", "Decor", 899),
    ],
    columns=["Product ID", "Product", "Category", "Price (₹)"],
)

zones = pd.DataFrame(
    [
        ("Uttar Pradesh", "201301", "Noida", 2, True),
        ("Uttar Pradesh", "226010", "Lucknow", 3, True),
        ("Delhi", "110001", "New Delhi", 1, True),
        ("Haryana", "122001", "Gurugram", 2, False),
        ("Punjab", "160001", "Chandigarh", 2, True),
        ("Himachal Pradesh", "171001", "Shimla", 4, False),
    ],
    columns=["State", "Pincode", "City", "Delivery Days", "COD Available"],
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📤 Upload & Browse", "♻️ Access Tiers", "🔗 Secure Sharing", "📍 Delivery Zones", "🗂️ Flat vs Hierarchical"]
)

with tab1:
    st.header("Browse sample storage contents")
    st.write("Illustrative file inventory representing the `lake` and `images` containers.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Sample lake files", "25")
    c2.metric("Sample product images", "20")
    c3.metric("Sample data formats", "CSV, JSON, TXT, SVG")
    choice = st.selectbox("Filter by format", ["All", "CSV", "JSON", "TXT"])
    view = files if choice == "All" else files[files["Format"] == choice]
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.subheader("Sample product catalogue")
    st.dataframe(products, use_container_width=True, hide_index=True)
    st.button("Upload project data", disabled=True, help="Disabled in the public offline demo. Configure your own Azure account to use the Azure implementation.")

with tab2:
    st.header("Storage access-tier planning")
    st.write("Access tiers help balance storage cost and retrieval frequency.")
    tier_info = pd.DataFrame(
        [
            ("Hot", "Frequently accessed data", "Higher storage cost; lower access cost"),
            ("Cool", "Infrequently accessed data", "Lower storage cost; higher access cost"),
            ("Archive", "Rarely accessed long-term data", "Lowest storage cost; rehydration required"),
        ],
        columns=["Tier", "Typical use", "Trade-off"],
    )
    st.dataframe(tier_info, use_container_width=True, hide_index=True)
    st.subheader("Illustrative file tier plan")
    st.dataframe(files[["File", "Access Tier", "Size (KB)"]], use_container_width=True, hide_index=True)
    st.caption("Example lifecycle thresholds from the practical: Cool after 60 days, Archive after 180 days, Delete after 2555 days.")
    st.button("Apply tiering to Azure", disabled=True, help="No Azure write operations are available in this demo.")

with tab3:
    st.header("Secure file-sharing concept")
    st.write(
        "The Azure implementation demonstrates short-lived, read-only "
        "User Delegation SAS links authenticated through Microsoft Entra ID."
    )
    st.code(
        "Permissions: Read only\n"
        "Example expiry: 30 minutes\n"
        "Authentication: Microsoft Entra ID\n"
        "Scope: Selected blob",
        language="text",
    )
    st.warning("This demo does not generate a real SAS token or a shareable URL.")
    st.button("Generate real SAS link", disabled=True, help="Requires your own Azure Storage account and identity.")

with tab4:
    st.header("Delivery-zone lookup")
    st.write("Sample data illustrating Azure Table Storage PartitionKey/RowKey lookups.")
    st.dataframe(zones, use_container_width=True, hide_index=True)
    left, right = st.columns(2)
    with left:
        pincode = st.text_input("Find by pincode", value="201301", max_chars=6)
        if st.button("Search sample zone"):
            result = zones[zones["Pincode"] == pincode]
            if result.empty:
                st.warning("No sample delivery zone found.")
            else:
                st.success("Sample record found")
                st.dataframe(result, use_container_width=True, hide_index=True)
    with right:
        state = st.selectbox("Filter by state", sorted(zones["State"].unique()))
        st.dataframe(zones[zones["State"] == state], use_container_width=True, hide_index=True)
    st.button("Load records into Azure Table Storage", disabled=True, help="Disabled in the public offline demo.")

with tab5:
    st.header("Flat namespace vs hierarchical namespace")
    st.write("Conceptual comparison of object-key prefixes and directory-aware Data Lake operations.")
    comparison = pd.DataFrame(
        [
            ("Folder representation", "Blob-name prefixes", "Directories and files"),
            ("Rename directory", "Typically copy + delete", "Directory-level rename operation"),
            ("Typical use", "Object storage", "Analytics / Data Lake workloads"),
            ("Namespace", "Flat", "Hierarchical Namespace (HNS)"),
        ],
        columns=["Concept", "Flat namespace", "Hierarchical namespace"],
    )
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    st.subheader("Illustrative operation comparison")
    a, b = st.columns(2)
    a.metric("Flat namespace", "Copy + Delete", "Multiple object operations")
    b.metric("Hierarchical namespace", "Rename", "Directory-level operation")
    st.caption("Actual performance depends on account configuration, data volume, and operation details.")
    st.button("Rename Azure directory", disabled=True, help="Disabled in the public offline demo.")
    st.button("Restore Azure directory", disabled=True, help="Disabled in the public offline demo.")

st.divider()
st.caption(
    "ShopNest Storage Locker | Educational Data Engineering Project | "
    "Sample data only — no live Azure connection"
)
