import plotly.graph_objects as go
import streamlit as st
from streamlit_option_menu import option_menu

import tools_database as db
import os
import re

# -------------- SETTINGS --------------
incomes = ["Salary", "Blog", "Other Income"]
expenses = ["Home", "Utilities", "Groceries", "Subscriptions", "Other Expenses", "Saving"]
currency = "USD"
page_title = "Income and Expense Tracker"
page_icon = ":money_with_wings:"  # emojis: https://www.webfx.com/tools/emoji-cheat-sheet/
layout = "centered"
# --------------------------------------

st.set_page_config(page_title=page_title, page_icon=page_icon, layout=layout)
st.title(page_title + " " + page_icon)

# --- HIDE STREAMLIT STYLE ---
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """

st.markdown(hide_st_style, unsafe_allow_html=True)

# --- CUSTOM WIDTH ---
def _max_width_(percent_width:int = 50):
    max_width_str = f"max-width: {percent_width}%;"
    st.markdown(f""" 
                <style> 
                .stMainBlockContainer{{{max_width_str}}}
                </style>    
                """, 
                unsafe_allow_html=True,
    )
    
_max_width_()

# --- NAVIGATION MENU ---
selected = option_menu(
    menu_title=None,
    options=["New Database","Data Entry", "Data Visualization", "Data Correction"],
    # https://icons.getbootstrap.com/
    icons=["database-add", "pencil-fill", "bar-chart-fill", "database-fill-exclamation"],
    orientation="horizontal",
)

# --- Search all databases in folder ---
def search_databases():
    databases = []
    for file in os.listdir("./"):
        if re.search(r"\.db$", file):
            databases.append(file)
    return databases

# --- CREATE NEW DATABASE ---
if selected == "New Database":
    st.header("New Database")
    with st.form("new_database"):
        database_name = st.text_input("Insert database name:")
        submitted = st.form_submit_button("Create Database")
        if submitted:
            db.create_database(database_name)
            st.success("Database created!")


# --- INPUT & SAVE PERIODS ---
if selected == "Data Entry":
    st.header(f"Data Entry in {currency}")
    with st.form("entry_form", clear_on_submit=True):
        database = st.selectbox("Select Database:", search_databases())
        date = st.date_input("Select date:", "today")
        
        "---"
        with st.expander("Income"):
            for income in incomes:
                st.number_input(f"{income}:", min_value=0, format="%i", step=10, key=income)
        with st.expander("Expenses"):
            for expense in expenses:
                st.number_input(f"{expense}:", min_value=0, format="%i", step=10, key=expense)

        "---"
        submitted = st.form_submit_button("Save Data")
        if submitted:
            incomes = {income: st.session_state[income] for income in incomes}
            expenses = {expense: st.session_state[expense] for expense in expenses}
            
            db.insert_period(database, date, incomes, expenses)
            st.success("Data saved!")


# --- PLOT PERIODS ---  
if selected == "Data Visualization":
    st.header("Data Visualization")
    with st.form("saved_periods"):
        database = st.selectbox("Select Database:", search_databases())
        period = st.selectbox("Select Period:", db.fetch_all_periods(database))
        submitted = st.form_submit_button("Plot Period")
        if submitted:
            # Get data from database
            period_data = db.get_period(database, period)
            expenses = period_data.get("outcomes")
            incomes = period_data.get("incomes")

            # Create metrics
            total_income = sum(incomes.values())
            total_expense = sum(expenses.values())
            remaining_budget = total_income - total_expense
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Income", f"{total_income} {currency}")
            col2.metric("Total Expense", f"{total_expense} {currency}")
            col3.metric("Remaining Budget", f"{remaining_budget} {currency}")

            # Create sankey chart
            label = list(incomes.keys()) + ["Total Income"] + list(expenses.keys())
            source = list(range(len(incomes))) + [len(incomes)] * len(expenses)
            target = [len(incomes)] * len(incomes) + [label.index(expense) for expense in expenses.keys()]
            value = list(incomes.values()) + list(expenses.values())

            # Data to dict, dict to sankey
            link = dict(source=source, target=target, value=value)
            node = dict(label=label, pad=20, thickness=30, color="#E694FF")
            data = go.Sankey(link=link, node=node)

            # Plot it!
            fig = go.Figure(data)
            fig.update_layout(margin=dict(l=0, r=0, t=5, b=5))
            st.plotly_chart(fig, width='stretch')
            

# --- DELETE OR UPDATE REGISTRY ---
if selected == "Data Correction":
    st.header("Data Correction")
    with st.form("correction_form", clear_on_submit=True):
        database = st.selectbox("Select Database:", search_databases())
        
        col1, col2 = st.columns(2)
        with col1:
            registry_to_delete = st.text_input("Insert date (YYYY-MM-DD) or id (int) to delete:")
            button_delete = st.form_submit_button("Delete registry")
            if button_delete and registry_to_delete:
                db.delete_registry(database, registry_to_delete)
                st.write("registry deleted!")

        with col2:
            registry_to_update = st.text_input("Insert date (YYYY-MM-DD) or id (int) to update:")
            update_button = st.form_submit_button("Update registry")
            if update_button and registry_to_update:
                # Asegúrate de que 'incomes' y 'expenses' están definidos en tu código antes de usar
                db.update_registry(database, registry_to_update, incomes, expenses)
                st.write("registry updated!")