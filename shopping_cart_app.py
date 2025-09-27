import streamlit as st
import pandas as pd
import csv
import json
from datetime import datetime

TAX_RATE = 0.07
DISCOUNT_THRESHOLD = 100.0
DISCOUNT_RATE = 0.10
ORDERS_CSV = "orders.csv"

PRODUCTS = {
    "P001": {"name": "Notebook",       "price": 12.50},
    "P002": {"name": "Pen Pack (5)",   "price": 3.99},
    "P003": {"name": "Water Bottle",   "price": 8.75},
    "P004": {"name": "Backpack",       "price": 45.00},
    "P005": {"name": "Headphones",     "price": 29.99},
}

### Functions
def calculate_totals(cart):
    subtotal = sum(PRODUCTS[pid]['price'] * quantity for pid, quantity in cart.items())
    discount = subtotal * DISCOUNT_RATE if subtotal >= DISCOUNT_THRESHOLD else 0
    tax = (subtotal - discount) * TAX_RATE
    total = subtotal - discount + tax
    return round(subtotal, 2), round(discount, 2), round(tax, 2), round(total, 2)

def save_order(cart, subtotal, discount, tax, total):
    header = ["timestamp", "items_json", "subtotal", "discount", "tax", "total"]
    timestamp = datetime.now().isoformat(timespec='seconds')
    row = [timestamp, json.dumps(cart), subtotal, discount, tax, total]
    try:
        with open(ORDERS_CSV, "r", encoding="utf-8"): pass
        file_exists = True
    except FileNotFoundError:
        file_exists = False
    with open(ORDERS_CSV, "a", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
        writer.writerow(row)

st.set_page_config(page_title="🛒 Shopping Cart", layout="centered")
st.title("🛒 Shopping Cart Simulator")

# Session cart
if "cart" not in st.session_state:
    st.session_state.cart = {}

# Products show
st.subheader("Available Products")
df = pd.DataFrame([
    {"ID": pid, "Name": info["name"], "Price": f"Rs {info['price']:.2f}"}
    for pid, info in PRODUCTS.items()
])
st.table(df)

# Add item
st.subheader("➕ Add to Cart")
pid = st.selectbox("Select Product", list(PRODUCTS.keys()), format_func=lambda x: f"{x} - {PRODUCTS[x]['name']}")
qty = st.number_input("Quantity", min_value=1, value=1)
if st.button("Add Item"):
    st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + qty
    st.success(f"Added {qty} x {PRODUCTS[pid]['name']}")

# View Cart
st.subheader("🛍️ Your Cart")
if st.session_state.cart:
    for pid, qty in list(st.session_state.cart.items()):
        item = PRODUCTS[pid]
        line_total = item["price"] * qty
        col1, col2, col3, col4, col5 = st.columns([3,1,2,2,1])
        col1.write(item["name"])
        col2.write(qty)
        col3.write(f"Rs {item['price']:.2f}")
        col4.write(f"Rs {line_total:.2f}")
        if col5.button("❌ Remove", key=pid):
            del st.session_state.cart[pid]
            st.rerun()

    subtotal, discount, tax, total = calculate_totals(st.session_state.cart)
    st.write(f"**Subtotal:** Rs {subtotal:.2f}")
    st.write(f"**Discount:** Rs {discount:.2f}")
    st.write(f"**Tax:** Rs {tax:.2f}")
    st.write(f"### Grand Total: Rs {total:.2f}")

    if st.button("✅ Checkout"):
        save_order(st.session_state.cart, subtotal, discount, tax, total)
        st.session_state.cart.clear()
        st.success("Order placed successfully! 🎉 Saved to orders.csv")
else:
    st.info("Cart is empty.")

# Order history
st.subheader("📜 Order History")
try:
    history = pd.read_csv(ORDERS_CSV)
    st.dataframe(history)
except FileNotFoundError:
    st.info("No orders placed yet.")
