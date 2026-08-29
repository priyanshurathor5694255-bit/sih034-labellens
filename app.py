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

@st.cache_resource
def load_reader():
    return easyocr.Reader(
        ["en"],
        gpu=False,
        verbose=False
    )


st.set_page_config(
    page_title="LabelLens",
    page_icon="🔍"
)

st.title("🔍 LabelLens")
st.write("AI Product Label Compliance Checker")

uploaded_file = st.file_uploader(
    "Upload Product Label Image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file:

    image = Image.open(uploaded_file)

 st.image(
    image,
    caption="Uploaded Product",
    width="stretch"
)

    if st.button("Analyze Label"):

        with st.spinner("Reading label..."):

           reader = load_reader()

            results = reader.readtext(
                np.array(image)
            )

            text = " ".join(
                [result[1] for result in results]
            )

        st.subheader("Extracted Text")

        st.text_area(
            "OCR Result",
            text,
            height=150
        )

        # Check important details

        checks = {

            "MRP": bool(
                re.search(
                    r"(MRP|₹|Rs)",
                    text,
                    re.IGNORECASE
                )
            ),

            "Net Quantity": bool(
                re.search(
                    r"(net weight|net wt|quantity|net qty)",
                    text,
                    re.IGNORECASE
                )
            ),

            "Manufacturer": bool(
                re.search(
                    r"(manufactured by|manufacturer|packed by)",
                    text,
                    re.IGNORECASE
                )
            ),

            "Consumer Care": bool(
                re.search(
                    r"(customer care|consumer care|helpline)",
                    text,
                    re.IGNORECASE
                )
            )
        }

        st.subheader("Compliance Check")

        found = 0

        for item, status in checks.items():

            if status:
                st.success(f"✅ {item}: Found")
                found += 1

            else:
                st.error(f"❌ {item}: Not Found")

        score = (found / len(checks)) * 100

        st.subheader("Final Result")

        st.metric(
            "Compliance Score",
            f"{score:.0f}%"
        )

        if score >= 75:
            st.success("🟢 GOOD – Most details detected")

        else:
            st.warning("🟡 NEEDS MANUAL REVIEW")
