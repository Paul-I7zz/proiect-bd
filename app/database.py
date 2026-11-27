import mysql.connector
from mysql.connector import pooling
import pandas as pd
import streamlit as st

@st.cache_resource
def get_pool():
    return pooling.MySQLConnectionPool(
        pool_name="transport_pool",
        pool_size=5,
        host="localhost",
        user="root",
        password="",
        database="transport_public"
    )

def run_query(query, params=None, fetch=True):
    conn = None
    cursor = None
    try:
        conn = get_pool().get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        if fetch:
            result = cursor.fetchall()
            return pd.DataFrame(result)
        else:
            conn.commit()
            return True
    except mysql.connector.Error as err:
        st.error(f"Eroare SQL: {err}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()