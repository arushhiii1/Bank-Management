import hashlib
import json
import os
import random
import string

import streamlit as st

DB_FILE = "bank_data.json"
MAX_DEPOSIT = 10000


# ---------------------------------------------------------------
# BANK CLASS (your logic, cleaned and fixed)
# ---------------------------------------------------------------
class Bank:
    def __init__(self, db_file=DB_FILE):
        self.db_file = db_file
        self.data = self._load()

    # ---------- file work ----------
    def _load(self):
        if not os.path.exists(self.db_file):
            return []
        try:
            with open(self.db_file, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def _save(self):
        with open(self.db_file, "w") as f:
            json.dump(self.data, f, indent=2)

    # ---------- helpers ----------
    @staticmethod
    def _hash_pin(pin):
        return hashlib.sha256(pin.encode()).hexdigest()

    def _generate_account(self):
        used = {u["account_no"] for u in self.data}
        while True:  # keep trying until the number is unique
            digits = random.choices(string.digits, k=3)
            letters = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$&", k=1)
            acc = digits + letters + special
            random.shuffle(acc)
            acc = "".join(acc)
            if acc not in used:
                return acc

    def _find_user(self, account_no, pin):
        account_no = account_no.strip()
        hashed = self._hash_pin(pin.strip())
        for u in self.data:
            if u["account_no"] == account_no and u["pin"] == hashed:
                return u
        return None

    # ---------- features ----------
    def create_account(self, name, age, email, phone, pin):
        name, email, phone, pin = name.strip(), email.strip(), phone.strip(), pin.strip()
        if not name:
            return False, "Name cannot be empty.", None
        if age < 18:
            return False, "You must be 18 or older.", None
        if "@" not in email or "." not in email:
            return False, "Enter a valid email.", None
        if not (phone.isdigit() and len(phone) == 10):
            return False, "Phone must be 10 digits.", None
        if not (pin.isdigit() and len(pin) == 4):
            return False, "PIN must be exactly 4 digits.", None

        acc = self._generate_account()
        self.data.append({
            "name": name,
            "age": int(age),
            "email": email,
            "phone": phone,
            "pin": self._hash_pin(pin),
            "account_no": acc,
            "balance": 0,
        })
        self._save()
        return True, "Account created successfully!", acc

    def deposit(self, account_no, pin, amount):
        user = self._find_user(account_no, pin)
        if not user:
            return False, "Wrong account number or PIN."
        if amount <= 0:
            return False, "Amount must be more than 0."
        if amount > MAX_DEPOSIT:
            return False, f"You can deposit at most {MAX_DEPOSIT} at a time."
        user["balance"] += amount
        self._save()
        return True, f"{amount} deposited. New balance: {user['balance']}"

    def withdraw(self, account_no, pin, amount):
        user = self._find_user(account_no, pin)
        if not user:
            return False, "Wrong account number or PIN."
        if amount <= 0:
            return False, "Amount must be more than 0."
        if amount > user["balance"]:
            return False, "Insufficient balance."
        user["balance"] -= amount
        self._save()
        return True, f"{amount} withdrawn. New balance: {user['balance']}"

    def get_details(self, account_no, pin):
        user = self._find_user(account_no, pin)
        if not user:
            return None
        return {k: v for k, v in user.items() if k != "pin"}  # never show PIN

    def update_details(self, account_no, pin, name, age, email, phone, new_pin):
        user = self._find_user(account_no, pin)
        if not user:
            return False, "Wrong account number or PIN."

        name, email, phone, new_pin = name.strip(), email.strip(), phone.strip(), new_pin.strip()

        if email and ("@" not in email or "." not in email):
            return False, "Enter a valid email."
        if phone and not (phone.isdigit() and len(phone) == 10):
            return False, "Phone must be 10 digits."
        if new_pin and not (new_pin.isdigit() and len(new_pin) == 4):
            return False, "New PIN must be exactly 4 digits."
        if age and age < 18:
            return False, "Age must be 18 or more."

        # empty = keep old value
        if name:
            user["name"] = name
        if age:
            user["age"] = int(age)
        if email:
            user["email"] = email
        if phone:
            user["phone"] = phone
        if new_pin:
            user["pin"] = self._hash_pin(new_pin)
        self._save()
        return True, "Details updated successfully!"

    def delete_account(self, account_no, pin):
        user = self._find_user(account_no, pin)
        if not user:
            return False, "Wrong account number or PIN."
        self.data.remove(user)
        self._save()
        return True, "Account deleted."


# ---------------------------------------------------------------
# STREAMLIT UI
# ---------------------------------------------------------------
st.set_page_config(page_title="Simple Bank", page_icon="🏦", layout="centered")
bank = Bank()

# remember who is logged in
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.acc = ""
    st.session_state.pin = ""

st.title("🏦 Simple Bank")
st.caption("A demo bank built with Python, OOP and Streamlit. Please do not enter real personal data.")


def go_to(page):
    st.session_state.pre_menu = page


def logout():
    st.session_state.logged_in = False
    st.session_state.acc = ""
    st.session_state.pin = ""


# ===============================================================
# BEFORE LOGIN: Home, Create Account, Login
# ===============================================================
if not st.session_state.logged_in:
    menu = st.sidebar.radio("Menu", ["Home", "Create Account", "Login"], key="pre_menu")

    if "deleted_msg" in st.session_state:
        st.success(st.session_state.pop("deleted_msg"))

    if menu == "Home":
        st.subheader("Welcome! 👋")
        st.write("New here? Create an account first. Already have one? Just log in.")
        col1, col2 = st.columns(2)
        col1.button("🆕 Create New Account", use_container_width=True,
                    on_click=go_to, args=("Create Account",))
        col2.button("🔐 Login to Existing Account", type="primary", use_container_width=True,
                    on_click=go_to, args=("Login",))
        st.info(f"Total accounts in this demo: {len(bank.data)}")

    elif menu == "Create Account":
        st.subheader("Create a new account")
        with st.form("create_form"):
            name = st.text_input("Name")
            age = st.number_input("Age", min_value=1, max_value=120, value=18, step=1)
            email = st.text_input("Email")
            phone = st.text_input("Phone (10 digits)", max_chars=10)
            pin = st.text_input("4-digit PIN", type="password", max_chars=4)
            submit = st.form_submit_button("Create account")
        if submit:
            ok, msg, acc = bank.create_account(name, int(age), email, phone, pin)
            if ok:
                st.success(msg)
                st.write("Your account number (save it, you need it to log in):")
                st.code(acc)
                st.balloons()
            else:
                st.error(msg)

    elif menu == "Login":
        st.subheader("🔐 Login")
        with st.form("login_form"):
            acc = st.text_input("Account number")
            pin = st.text_input("PIN", type="password", max_chars=4)
            submit = st.form_submit_button("Login")
        if submit:
            if bank.get_details(acc, pin):
                st.session_state.logged_in = True
                st.session_state.acc = acc.strip()
                st.session_state.pin = pin.strip()
                st.rerun()
            else:
                st.error("Wrong account number or PIN.")

# ===============================================================
# AFTER LOGIN: Show Details, Deposit, Withdraw, Update, Delete
# ===============================================================
else:
    acc = st.session_state.acc
    pin = st.session_state.pin
    me = bank.get_details(acc, pin)

    if me is None:  # account gone or PIN changed elsewhere
        logout()
        st.rerun()

    st.sidebar.success(f"Logged in as {me['name']}")
    if st.sidebar.button("🚪 Logout"):
        logout()
        st.rerun()

    menu = st.sidebar.radio(
        "Menu",
        ["Show Details", "Deposit", "Withdraw", "Update Details", "Delete Account"],
    )

    if menu == "Show Details":
        st.subheader("My details")
        st.metric("Balance", me["balance"])
        st.write(f"**Name:** {me['name']}")
        st.write(f"**Age:** {me['age']}")
        st.write(f"**Email:** {me['email']}")
        st.write(f"**Phone:** {me['phone']}")
        st.write("**Account number:**")
        st.code(me["account_no"])

    elif menu == "Deposit":
        st.subheader("Deposit money")
        st.write(f"Current balance: **{me['balance']}**")
        with st.form("deposit_form"):
            amount = st.number_input(f"Amount (max {MAX_DEPOSIT})", min_value=0, step=100)
            submit = st.form_submit_button("Deposit")
        if submit:
            ok, msg = bank.deposit(acc, pin, int(amount))
            (st.success if ok else st.error)(msg)

    elif menu == "Withdraw":
        st.subheader("Withdraw money")
        st.write(f"Current balance: **{me['balance']}**")
        with st.form("withdraw_form"):
            amount = st.number_input("Amount", min_value=0, step=100)
            submit = st.form_submit_button("Withdraw")
        if submit:
            ok, msg = bank.withdraw(acc, pin, int(amount))
            (st.success if ok else st.error)(msg)

    elif menu == "Update Details":
        st.subheader("Update my details")
        st.caption("Leave a box empty (or age = 0) to keep the old value. Account number and balance cannot be changed.")
        with st.form("update_form"):
            name = st.text_input("New name")
            age = st.number_input("New age (0 = no change)", min_value=0, max_value=120, value=0, step=1)
            email = st.text_input("New email")
            phone = st.text_input("New phone (10 digits)", max_chars=10)
            new_pin = st.text_input("New 4-digit PIN", type="password", max_chars=4)
            submit = st.form_submit_button("Update")
        if submit:
            ok, msg = bank.update_details(acc, pin, name, int(age), email, phone, new_pin)
            if ok and new_pin.strip():
                st.session_state.pin = new_pin.strip()  # keep login working
            (st.success if ok else st.error)(msg)

    elif menu == "Delete Account":
        st.subheader("Delete my account")
        st.warning("This cannot be undone.")
        with st.form("delete_form"):
            sure = st.checkbox("Yes, I really want to delete my account")
            submit = st.form_submit_button("Delete")
        if submit:
            if not sure:
                st.info("Deletion cancelled. Tick the box to confirm.")
            else:
                ok, msg = bank.delete_account(acc, pin)
                if ok:
                    logout()
                    st.session_state.deleted_msg = msg
                    st.rerun()
                else:
                    st.error(msg)