import streamlit as st
import pymupdf
import cv2
import numpy as np
import easyocr
import re

@st.cache_resource
def load_reader():
    try:
        return easyocr.Reader(['en'])
    except Exception as e:
        st.error(f"Failed to load EasyOCR: {e}")
        raise

reader = load_reader()

uploaded_file = st.file_uploader(
    "Upload Document",
    type=["pdf", "jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    file_type = uploaded_file.name.split(".")[-1].lower()

    print(file_type)

    # ================= PDF =================
    if file_type == "pdf":

        doc = pymupdf.open(
            stream=uploaded_file.read(),
            filetype="pdf"
        )

        page = doc[0]  # first and only page
        pix = page.get_pixmap(dpi=300)

        image = np.frombuffer(
            pix.samples,
            dtype=np.uint8
        ).reshape(
            pix.height,
            pix.width,
            pix.n
        )

        # Convert to BGR for OpenCV/EasyOCR
        if pix.n == 4:
            image = cv2.cvtColor(
                image,
                cv2.COLOR_RGBA2BGR
            )
        else:
            image = cv2.cvtColor(
                image,
                cv2.COLOR_RGB2BGR
            )

    # ================= JPG/PNG =================
    else:

        file_bytes = np.asarray(
            bytearray(uploaded_file.read()),
            dtype=np.uint8
        )

        image = cv2.imdecode(
            file_bytes,
            cv2.IMREAD_COLOR
        )

    results = reader.readtext(image)
   


    phone_pattern1 = r"(?:\+91[- ]?)?\d{10}"
    phone_pattern2 = r"\d{10}\s\b\s\d{10}"
   



    redaction_boxes = []
    address_started = False
   

    for box,text,conf in results:
        print(text)
        if re.search(phone_pattern1,text):
            redaction_boxes.append(box)
        elif re.search(phone_pattern2,text):
            redaction_boxes.append(box)
        if text.lower().strip() in ["address","contact","contact.","address."]:
            address_started = True

        if address_started:
            redaction_boxes.append(box)
        

    
    

    for box in redaction_boxes:
        xs = [int(p[0]) for p in box]
        ys = [int(p[1]) for p in box]
        x1 = min(xs)
        y1 = min(ys)
        x2 = max(xs)
        y2 = max(ys)
        
        cv2.rectangle(image,(x1,y1),(x2,y2),(0,0,0),-1)
    st.image(
    cv2.cvtColor(image, cv2.COLOR_BGR2RGB),
    caption="Redacted Document")

    success, buffer = cv2.imencode(".png", image)
    if success:
        image_bytes = buffer.tobytes()
        st.download_button(
        label="Download Redacted Document",
        data=image_bytes,
        file_name="redacted_document.png",
        mime="image/png"
    )
    
















