import ssl
import certifi

ssl._create_default_https_context = lambda: ssl.create_default_context(
    cafile=certifi.where()
)

import streamlit as st
import easyocr
from PIL import Image
import numpy as np
import re
from datetime import datetime


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="LabelLens",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM UI
# ==================================================

st.markdown("""
<style>

.main {
    background-color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.hero {
    padding: 2rem;
    border-radius: 20px;
    background: linear-gradient(135deg, #1e3a8a, #2563eb);
    color: white;
    margin-bottom: 2rem;
}

.card {
    padding: 1.2rem;
    border-radius: 15px;
    background-color: white;
    border: 1px solid #e5e7eb;
    margin-bottom: 1rem;
}

.small-text {
    color: #64748b;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD OCR MODEL
# ==================================================

@st.cache_resource
def load_ocr():
    return easyocr.Reader(
        ['en'],
        gpu=False
    )


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def contains_any(text, keywords):
    return any(
        keyword.lower() in text.lower()
        for keyword in keywords
    )


def find_first(pattern, text):
    match = re.search(
        pattern,
        text,
        re.IGNORECASE
    )
    if match:
        return match.group()
    return "Not clearly detected"


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🔍 LabelLens")

    st.caption(
        "AI-Powered Product Label Analyzer"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "🏠 Home",
            "📷 Analyze Label",
            "📚 Compliance Guide",
            "ℹ️ About"
        ]
    )

    st.divider()

    st.caption(
        "AI-Assisted Preliminary Screening"
    )


# ==================================================
# HOME PAGE
# ==================================================

if page == "🏠 Home":

    st.markdown("""
    <div class="hero">
        <h1>🔍 LabelLens</h1>
        <h3>Smart Product Label Compliance Assistant</h3>
        <p>
        Upload a packaged product label and let AI
        extract important information, identify
        potentially missing declarations, and generate
        an easy-to-understand screening report.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🚀 How LabelLens Works")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.info("""
        📷

        **Upload**

        Upload or capture a product label.
        """)

    with col2:
        st.info("""
        🤖

        **Read**

        OCR extracts visible text.
        """)

    with col3:
        st.info("""
        🛡️

        **Analyze**

        Important declarations are screened.
        """)

    with col4:
        st.info("""
        📊

        **Report**

        Get score, findings and suggestions.
        """)

    st.divider()

    st.subheader("✨ Key Features")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.success("""
        🤖 AI OCR

        Extracts text from product labels.
        """)

    with c2:
        st.success("""
        🛡️ Smart Screening

        Detects important label information.
        """)

    with c3:
        st.success("""
        📄 Instant Report

        Download your analysis report.
        """)

    st.divider()

    st.info(
        "👈 Use the sidebar and select "
        "**Analyze Label** to start."
    )


# ==================================================
# ANALYZE PAGE
# ==================================================

elif page == "📷 Analyze Label":

    st.title("📷 Analyze Product Label")

    st.write(
        "Provide product information and upload "
        "or capture a clear label image."
    )

    st.divider()


    # ----------------------------------------------
    # PRODUCT DETAILS
    # ----------------------------------------------

    st.subheader("📦 Product Details")

    col1, col2 = st.columns(2)

    with col1:

        product_type = st.selectbox(
            "Product Category",
            [
                "Food & Beverage",
                "Cosmetics",
                "Household Product",
                "Electronics",
                "Clothing",
                "Other Packaged Product"
            ]
        )

    with col2:

        is_imported = st.checkbox(
            "Imported Product"
        )


    st.divider()


    # ----------------------------------------------
    # IMAGE INPUT
    # ----------------------------------------------

    st.subheader("📸 Upload or Capture Label")

    input_method = st.radio(
        "Choose Input Method",
        [
            "📁 Upload Image",
            "📷 Use Camera"
        ],
        horizontal=True
    )

    image_source = None

    if input_method == "📁 Upload Image":

        image_source = st.file_uploader(
            "Upload Product Label",
            type=["jpg", "jpeg", "png"]
        )

    else:

        image_source = st.camera_input(
            "Take a clear photo of the product label"
        )


    # ----------------------------------------------
    # IMAGE PREVIEW
    # ----------------------------------------------

    if image_source is not None:

        image = Image.open(image_source)

        st.divider()

        st.subheader("🖼️ Label Preview")

        col1, col2 = st.columns([2, 1])

        with col1:

            st.image(
                image,
                use_container_width=True
            )

        with col2:

            width, height = image.size

            st.metric(
                "Width",
                f"{width}px"
            )

            st.metric(
                "Height",
                f"{height}px"
            )

            if width >= 800:
                st.success(
                    "🟢 Image resolution looks good"
                )
            else:
                st.warning(
                    "🟡 Higher resolution may improve OCR"
                )


        st.divider()


        # ------------------------------------------
        # START ANALYSIS
        # ------------------------------------------

        if st.button(
            "🚀 Start AI Analysis",
            use_container_width=True
        ):

            progress = st.progress(0)

            status = st.empty()

            status.write("📷 Processing image...")
            progress.progress(20)

            image_np = np.array(image)

            status.write("🤖 Loading AI OCR...")
            progress.progress(40)

            reader = load_ocr()

            status.write("🔍 Extracting label text...")
            progress.progress(60)

            result = reader.readtext(
                image_np
            )

            extracted_text = " ".join(
                [text for _, text, _ in result]
            )

            avg_confidence = 0

            if result:

                avg_confidence = int(
                    sum(
                        confidence
                        for _, _, confidence
                        in result
                    )
                    / len(result)
                    * 100
                )

            status.write(
                "🛡️ Applying compliance checks..."
            )

            progress.progress(80)


            # ======================================
            # COMPLIANCE CHECKS
            # ======================================

            text = extracted_text.lower()

            checks = {}

            # Product Name
            checks["Product / Commodity Name"] = {
                "status": "Detected",
                "value": "Label text available",
                "suggestion":
                "Ensure the product name is clearly visible."
            }


            # Manufacturer
            manufacturer_detected = contains_any(
                text,
                [
                    "manufactured by",
                    "manufacturer",
                    "packed by",
                    "marketed by"
                ]
            )

            checks["Manufacturer / Packer"] = {
                "status":
                "Detected"
                if manufacturer_detected
                else "Missing",

                "value":
                "Manufacturer-related declaration detected"
                if manufacturer_detected
                else "Not clearly detected",

                "suggestion":
                "Add manufacturer or packer details clearly."
            }


            # Address
            address_detected = contains_any(
                text,
                [
                    "address",
                    "india",
                    "pincode",
                    "pin code",
                    "road",
                    "street"
                ]
            )

            checks["Address Details"] = {
                "status":
                "Detected"
                if address_detected
                else "Needs Review",

                "value":
                "Address-related information detected"
                if address_detected
                else "Not clearly detected",

                "suggestion":
                "Verify that the complete required address is present."
            }


            # Net Quantity
            quantity_pattern = (
                r'\b\d+(\.\d+)?\s?'
                r'(g|kg|ml|l|gram|grams|'
                r'litre|litres)\b'
            )

            quantity_match = re.search(
                quantity_pattern,
                text,
                re.IGNORECASE
            )

            checks["Net Quantity"] = {
                "status":
                "Detected"
                if quantity_match
                else "Missing",

                "value":
                quantity_match.group()
                if quantity_match
                else "Not clearly detected",

                "suggestion":
                "Add a clear net quantity declaration."
            }


            # MRP
            mrp_pattern = (
                r'(mrp|rs\.?|₹)\s*'
                r'\d+(\.\d+)?'
            )

            mrp_match = re.search(
                mrp_pattern,
                text,
                re.IGNORECASE
            )

            checks["MRP / Retail Sale Price"] = {
                "status":
                "Detected"
                if mrp_match
                else "Missing",

                "value":
                mrp_match.group()
                if mrp_match
                else "Not clearly detected",

                "suggestion":
                "Ensure the retail sale price is clearly declared."
            }


            # Date
            date_detected = contains_any(
                text,
                [
                    "mfg",
                    "manufacturing",
                    "packed on",
                    "best before",
                    "expiry",
                    "exp"
                ]
            )

            checks["Date Information"] = {
                "status":
                "Detected"
                if date_detected
                else "Needs Review",

                "value":
                "Date-related declaration detected"
                if date_detected
                else "Not clearly detected",

                "suggestion":
                "Verify applicable manufacturing or date information."
            }


            # Consumer Care
            email_pattern = (
                r'[a-zA-Z0-9._%+-]+'
                r'@'
                r'[a-zA-Z0-9.-]+'
                r'\.[a-zA-Z]{2,}'
            )

            phone_pattern = (
                r'\b\d{10}\b'
            )

            consumer_detected = (
                bool(
                    re.search(
                        email_pattern,
                        extracted_text
                    )
                )
                or bool(
                    re.search(
                        phone_pattern,
                        extracted_text
                    )
                )
                or contains_any(
                    text,
                    [
                        "consumer care",
                        "customer care",
                        "helpline"
                    ]
                )
            )

            checks["Consumer Care"] = {
                "status":
                "Detected"
                if consumer_detected
                else "Missing",

                "value":
                "Contact information detected"
                if consumer_detected
                else "Not clearly detected",

                "suggestion":
                "Add clear consumer-care contact details."
            }


            # Batch
            batch_detected = contains_any(
                text,
                [
                    "batch",
                    "batch no",
                    "batch number",
                    "lot"
                ]
            )

            checks["Batch / Lot Number"] = {
                "status":
                "Detected"
                if batch_detected
                else "Needs Review",

                "value":
                "Batch/lot information detected"
                if batch_detected
                else "Not clearly detected",

                "suggestion":
                "Verify batch or lot identification."
            }


            # Country of Origin
            if is_imported:

                origin_detected = contains_any(
                    text,
                    [
                        "country of origin",
                        "made in",
                        "imported from"
                    ]
                )

                checks["Country of Origin"] = {
                    "status":
                    "Detected"
                    if origin_detected
                    else "Missing",

                    "value":
                    "Origin information detected"
                    if origin_detected
                    else "Not clearly detected",

                    "suggestion":
                    "Clearly declare the country of origin."
                }


            progress.progress(100)

            status.success(
                "✅ Analysis Complete!"
            )


            # ======================================
            # STORE RESULTS
            # ======================================

            st.session_state["analysis"] = {
                "checks": checks,
                "score": None,
                "text": extracted_text,
                "confidence": avg_confidence,
                "product_type": product_type,
                "is_imported": is_imported
            }


            # ======================================
            # SCORE CALCULATION
            # ======================================

            total = len(checks)

            detected = sum(
                1
                for item in checks.values()
                if item["status"] == "Detected"
            )

            review = sum(
                1
                for item in checks.values()
                if item["status"] == "Needs Review"
            )

            missing = sum(
                1
                for item in checks.values()
                if item["status"] == "Missing"
            )

            score = int(
                (
                    detected
                    + (review * 0.5)
                )
                / total
                * 100
            )

            st.session_state["analysis"]["score"] = score


            # ======================================
            # DASHBOARD
            # ======================================

            st.divider()

            st.header("📊 Compliance Dashboard")

            c1, c2, c3, c4 = st.columns(4)

            with c1:
                st.metric(
                    "Score",
                    f"{score}%"
                )

            with c2:
                st.metric(
                    "Detected",
                    detected
                )

            with c3:
                st.metric(
                    "Review",
                    review
                )

            with c4:
                st.metric(
                    "Missing",
                    missing
                )


            st.progress(score)


            # ======================================
            # RISK LEVEL
            # ======================================

            if score >= 85:

                st.success(
                    "🟢 LOW RISK — Most screening checks were detected."
                )

            elif score >= 60:

                st.warning(
                    "🟡 MEDIUM RISK — Manual verification is recommended."
                )

            else:

                st.error(
                    "🔴 HIGH RISK — Multiple items require attention."
                )


            # ======================================
            # OCR CONFIDENCE
            # ======================================

            st.subheader(
                "🤖 OCR Confidence"
            )

            st.metric(
                "Average OCR Confidence",
                f"{avg_confidence}%"
            )


            if avg_confidence < 60:

                st.warning(
                    "Low OCR confidence detected. "
                    "A clearer image may improve results."
                )


            # ======================================
            # DETAILED RESULTS
            # ======================================

            st.divider()

            st.header(
                "📋 Detailed Compliance Matrix"
            )

            for name, item in checks.items():

                status_value = item["status"]

                if status_value == "Detected":

                    icon = "🟢"

                elif status_value == "Needs Review":

                    icon = "🟡"

                else:

                    icon = "🔴"


                with st.expander(
                    f"{icon} {name} — {status_value}"
                ):

                    st.write(
                        "**Detected Information:**"
                    )

                    st.write(
                        item["value"]
                    )

                    st.write(
                        "**Recommendation:**"
                    )

                    st.info(
                        item["suggestion"]
                    )


            # ======================================
            # EXTRACTED TEXT
            # ======================================

            st.divider()

            st.header(
                "📝 Extracted Label Text"
            )

            st.text_area(
                "OCR Output",
                extracted_text,
                height=250
            )


            # ======================================
            # RECOMMENDATIONS
            # ======================================

            st.divider()

            st.header(
                "💡 Smart Recommendations"
            )

            action_number = 1

            for name, item in checks.items():

                if item["status"] != "Detected":

                    st.warning(
                        f"{action_number}. "
                        f"**{name}:** "
                        f"{item['suggestion']}"
                    )

                    action_number += 1


            if action_number == 1:

                st.success(
                    "All selected screening checks "
                    "were detected."
                )


            # ======================================
            # REPORT
            # ======================================

            st.divider()

            st.header(
                "📄 Download Screening Report"
            )

            report = f"""
LABELLENS
AI-ASSISTED PRODUCT LABEL SCREENING REPORT

================================================

ANALYSIS DATE:
{datetime.now().strftime("%d %B %Y")}

PRODUCT CATEGORY:
{product_type}

IMPORTED PRODUCT:
{"Yes" if is_imported else "No"}

================================================

PRELIMINARY SCREENING SCORE:
{score}%

RISK LEVEL:
{"LOW" if score >= 85 else "MEDIUM" if score >= 60 else "HIGH"}

OCR CONFIDENCE:
{avg_confidence}%

================================================

DETAILED FINDINGS

"""

            for name, item in checks.items():

                report += f"""
{name}

Status: {item["status"]}

Detected Information:
{item["value"]}

Recommendation:
{item["suggestion"]}

------------------------------------------------
"""


            report += """

DISCLAIMER

This is an AI-assisted preliminary screening tool.

Results depend on image quality and OCR accuracy.

The report should not be treated as an official
legal certification, inspection result, or final
regulatory decision.

Manual and expert verification may be required.
"""


            st.download_button(
                label="📥 Download Full Report",
                data=report,
                file_name="LabelLens_Report.txt",
                mime="text/plain",
                use_container_width=True
            )


# ==================================================
# COMPLIANCE GUIDE
# ==================================================

elif page == "📚 Compliance Guide":

    st.title("📚 Compliance Guide")

    st.write(
        "This section explains the key information "
        "screened by LabelLens."
    )

    guides = {

        "📦 Product / Commodity Name":
        "The product should be clearly identifiable.",

        "🏭 Manufacturer / Packer":
        "Relevant manufacturer or packer details should be clearly declared.",

        "📍 Address":
        "Relevant address information should be available for verification.",

        "⚖️ Net Quantity":
        "The quantity of the product should be clearly stated.",

        "💰 MRP / Retail Sale Price":
        "The applicable retail sale price declaration should be visible.",

        "📅 Date Information":
        "Applicable manufacturing, packing, best-before or expiry information should be verifiable.",

        "☎️ Consumer Care":
        "Consumer contact information should be clearly available.",

        "🌍 Country of Origin":
        "Relevant for imported products.",

        "🔢 Batch / Lot":
        "Useful for product identification and traceability."
    }

    for title, description in guides.items():

        with st.expander(title):

            st.write(description)


# ==================================================
# ABOUT PAGE
# ==================================================

elif page == "ℹ️ About":

    st.title("ℹ️ About LabelLens")

    st.subheader(
        "The Problem"
    )

    st.write(
        "Product labels can contain a large amount "
        "of important information. Manual checking "
        "can be time-consuming and prone to oversight."
    )

    st.subheader(
        "Our Solution"
    )

    st.write(
        "LabelLens uses OCR and rule-based screening "
        "to extract label information and highlight "
        "potentially missing or unclear declarations."
    )

    st.subheader(
        "Technology"
    )

    st.write("""
    • Python  
    • Streamlit  
    • EasyOCR  
    • Image Processing  
    • Regex Pattern Detection  
    • Rule-Based Screening
    """)

    st.info(
        "LabelLens is designed as an AI-assisted "
        "preliminary screening solution."
    )