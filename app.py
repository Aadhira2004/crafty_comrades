import streamlit as st
import pandas as pd
import os
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

# ---------- CONFIG ----------
st.set_page_config(page_title="Crafty Comrades", layout="centered")

UPLOAD_FOLDER = "uploads"
EXCEL_FILE = "orders.xlsx"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ---------- PASTEL UI ----------
st.markdown("""
    <style>
    body {
        background-color: #FDF6F9;
    }
    .stButton>button {
        background-color: #F8C8DC;
        color: black;
        border-radius: 12px;
        height: 3em;
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.title("Crafty Comrades ✨")
st.subheader("Custom Posters & Polaroids 💖")

st.markdown("""
📍 Near A2B, Vadapalani Metro Station, Chennai – 600026  
50% advance required ✔️  
Delivery extra / Store pickup available  
Bouquets Available 🌸  
Wholesale Available  
""")

# ---------- PRICES ----------
prices = {
    "A4": 60,
    "A5": 40,
    "A6": 15,
    "Polaroid": 6
}

# ---------- FORM ----------
st.header("Place Your Order 🛍")

name = st.text_input("Customer Name")
contact = st.text_input("Contact Number")
address = st.text_area("Delivery Address")
product = st.selectbox("Select Product", list(prices.keys()))
quantity = st.number_input("Quantity", min_value=1, step=1)

description = st.text_area("Describe your image idea (optional)")

uploaded_files = st.file_uploader(
    "Upload Images (Multiple allowed)",
    type=["jpg", "jpeg", "png", "pdf"],
    accept_multiple_files=True
)

# ---------- CALCULATIONS ----------
total = prices[product] * quantity
advance = total * 0.5

st.markdown(f"### 💰 Total: ₹{total}")
st.markdown(f"### 💵 Advance (50%): ₹{advance}")

# ---------- SAVE ORDER ----------
if st.button("Confirm Order 🎉"):

    if name and contact:

        saved_files = []

        for file in uploaded_files:
            file_path = os.path.join(UPLOAD_FOLDER, file.name)
            with open(file_path, "wb") as f:
                f.write(file.getbuffer())
            saved_files.append(file.name)

        order_data = {
            "Date": datetime.now(),
            "Name": name,
            "Contact": contact,
            "Address": address,
            "Product": product,
            "Quantity": quantity,
            "Total": total,
            "Advance": advance,
            "Description": description,
            "Files": ", ".join(saved_files)
        }

        df = pd.DataFrame([order_data])

        if os.path.exists(EXCEL_FILE):
            existing = pd.read_excel(EXCEL_FILE)
            df = pd.concat([existing, df], ignore_index=True)

        df.to_excel(EXCEL_FILE, index=False)

        st.success("Your order is confirmed 😊 It will be ready within 2 days.")

        # ---------- GENERATE INVOICE ----------
        invoice_name = f"invoice_{name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        doc = SimpleDocTemplate(invoice_name)
        elements = []

        styles = getSampleStyleSheet()
        elements.append(Paragraph("Crafty Comrades ✨", styles["Title"]))
        elements.append(Spacer(1, 0.3 * inch))

        invoice_text = f"""
        Customer: {name}<br/>
        Contact: {contact}<br/>
        Product: {product}<br/>
        Quantity: {quantity}<br/>
        Total: ₹{total}<br/>
        Advance: ₹{advance}<br/><br/>
        Thank you for choosing Crafty Comrades 💖
        """

        elements.append(Paragraph(invoice_text, styles["Normal"]))
        doc.build(elements)

        with open(invoice_name, "rb") as f:
            st.download_button(
                "Download Invoice PDF",
                f,
                file_name=invoice_name
            )

# ---------- OWNER SECTION ----------
st.markdown("---")
st.header("Owner Panel 🔐")

if st.checkbox("Show All Orders"):

    if os.path.exists(EXCEL_FILE):
        df = pd.read_excel(EXCEL_FILE)
        st.dataframe(df)

        with open(EXCEL_FILE, "rb") as f:
            st.download_button(
                "Download Orders Excel 📊",
                f,
                file_name="orders.xlsx"
            )
    else:
        st.info("No orders yet.")
