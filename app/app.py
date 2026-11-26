import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date, timedelta, datetime

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="transport_public"
    )

def run_query(query, params=None, fetch=True):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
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
        cursor.close()
        conn.close()

st.set_page_config(page_title="Transport Public", layout="wide")

# Initializare stare sesiune pentru autentificare
if "user" not in st.session_state:
    st.session_state["user"] = None

# ================= ECRAN DE AUTENTIFICARE =================
if st.session_state["user"] is None:
    st.title("Autentificare - Gestiune Transport Public")
    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        with st.form("login_form"):
            username = st.text_input("Utilizator (ex: admin, dispecer, parc, vanzari)")
            parola = st.text_input("Parola (1234)", type="password")
            if st.form_submit_button("Autentificare", use_container_width=True):
                df_u = run_query(
                    "SELECT id_utilizator, username, rol, nume_afisat FROM Utilizatori WHERE username = %s AND parola = %s",
                    (username.strip(), parola.strip())
                )
                if df_u is not None and not df_u.empty:
                    st.session_state["user"] = df_u.iloc[0].to_dict()
                    st.rerun()
                else:
                    st.error("Utilizator sau parola incorecta.")
    st.stop()

# ================= BARA LATERALA (UTILIZATOR LOGAT) =================
user = st.session_state["user"]
rol = user["rol"]

with st.sidebar:
    st.success(f"Conectat: **{user['nume_afisat']}**")
    st.info(f"Rol: **{rol}**")
    if st.button("Deconectare (Logout)", use_container_width=True):
        st.session_state["user"] = None
        st.rerun()

st.title("Sistem de Gestiune Transport Public")

# ================= 1. DISPECER =================
if rol == "Dispecer":
    t_rute, t_curse, t_inc = st.tabs(["Rute si Statii", "Alocare Curse", "Incidente si Devieri"])

    with t_rute:
        st.subheader("Rute disponibile")
        df_r = run_query("SELECT * FROM Rute")
        if df_r is not None:
            st.dataframe(df_r, use_container_width=True)
        with st.form("add_ruta"):
            ind = st.text_input("Indicativ Linie (ex: Linia 8)")
            den = st.text_input("Denumire Traseu")
            if st.form_submit_button("Adauga Ruta") and ind.strip():
                if run_query("INSERT INTO Rute (indicativ_linie, denumire) VALUES (%s, %s)", (ind.strip(), den.strip()), fetch=False):
                    st.success("Ruta adaugata.")
                    st.rerun()

    with t_curse:
        st.subheader("Program Curse")
        df_c = run_query("""
            SELECT c.id_cursa, c.data_ora_plecare, r.indicativ_linie, v.nr_inmatriculare, a.nume AS sofer
            FROM Curse c
            JOIN Rute r ON c.id_ruta = r.id_ruta
            JOIN Vehicule v ON c.id_vehicul = v.id_vehicul
            JOIN Angajati a ON c.id_angajat = a.id_angajat
            ORDER BY c.data_ora_plecare DESC
        """)
        if df_c is not None:
            st.dataframe(df_c, use_container_width=True)

        df_rut = run_query("SELECT id_ruta, indicativ_linie FROM Rute")
        df_veh = run_query("SELECT id_vehicul, nr_inmatriculare FROM Vehicule WHERE status = 'Activ'")
        df_sof = run_query("SELECT id_angajat, nume FROM Angajati WHERE functie LIKE '%Sofer%'")

        if df_rut is not None and df_veh is not None and df_sof is not None and not df_veh.empty and not df_sof.empty:
            r_map = dict(zip(df_rut["indicativ_linie"], df_rut["id_ruta"]))
            v_map = dict(zip(df_veh["nr_inmatriculare"], df_veh["id_vehicul"]))
            s_map = dict(zip(df_sof["nume"], df_sof["id_angajat"]))
            with st.form("add_cursa"):
                r_sel = st.selectbox("Ruta", list(r_map.keys()))
                v_sel = st.selectbox("Vehicul Activ", list(v_map.keys()))
                s_sel = st.selectbox("Sofer", list(s_map.keys()))
                data_p = st.date_input("Data plecare", value=date.today())
                ora_p = st.time_input("Ora plecare", value=datetime.now().time())
                if st.form_submit_button("Programeaza Cursa"):
                    dt = datetime.combine(data_p, ora_p)
                    if run_query(
                        "INSERT INTO Curse (id_ruta, id_vehicul, id_angajat, data_ora_plecare) VALUES (%s, %s, %s, %s)",
                        (int(r_map[r_sel]), int(v_map[v_sel]), int(s_map[s_sel]), dt),
                        fetch=False
                    ):
                        st.success("Cursa programata.")
                        st.rerun()

    with t_inc:
        st.subheader("Incidente Inregistrate")
        df_i = run_query("""
            SELECT i.id_incident, v.nr_inmatriculare, i.tip_incident, i.descriere
            FROM Incidente i
            JOIN Vehicule v ON i.id_vehicul = v.id_vehicul
            ORDER BY i.id_incident DESC
        """)
        if df_i is not None:
            st.dataframe(df_i, use_container_width=True)

        df_v_all = run_query("SELECT id_vehicul, nr_inmatriculare FROM Vehicule")
        if df_v_all is not None and not df_v_all.empty:
            v_all_map = dict(zip(df_v_all["nr_inmatriculare"], df_v_all["id_vehicul"]))
            with st.form("add_inc"):
                v_inc = st.selectbox("Vehicul implicat", list(v_all_map.keys()))
                tip_i = st.selectbox("Tip incident", ["Blocaj trafic / Deviere", "Defectiune tehnica", "Accident usor", "Intarziere"])
                desc_i = st.text_area("Descriere incident / ruta alternativa")
                if st.form_submit_button("Inregistreaza Incident"):
                    if run_query(
                        "INSERT INTO Incidente (id_vehicul, tip_incident, descriere) VALUES (%s, %s, %s)",
                        (int(v_all_map[v_inc]), tip_i, desc_i.strip()),
                        fetch=False
                    ):
                        st.success("Incident salvat.")
                        st.rerun()

# ================= 2. RESPONSABIL PARC AUTO =================
elif rol == "Responsabil Parc Auto":
    t_veh, t_rev = st.tabs(["Vehicule si Depouri", "Revizii Tehnice"])

    with t_veh:
        st.subheader("Flota Vehicule")
        df_veh = run_query("""
            SELECT v.id_vehicul, v.nr_inmatriculare, v.capacitate, v.status, d.nume_depou
            FROM Vehicule v
            JOIN Depouri d ON v.id_depou = d.id_depou
            ORDER BY v.id_vehicul
        """)
        if df_veh is not None:
            st.dataframe(df_veh, use_container_width=True)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**Adauga Vehicul**")
            df_dep = run_query("SELECT id_depou, nume_depou FROM Depouri")
            dep_map = dict(zip(df_dep["nume_depou"], df_dep["id_depou"])) if df_dep is not None and not df_dep.empty else {}
            with st.form("add_veh"):
                dep_s = st.selectbox("Depou", list(dep_map.keys()))
                nr_i = st.text_input("Nr. Inmatriculare")
                cap = st.number_input("Capacitate", min_value=1, value=80)
                stat = st.selectbox("Status", ["Activ", "In service", "Retras"])
                if st.form_submit_button("Adauga") and nr_i.strip():
                    if run_query(
                        "INSERT INTO Vehicule (id_depou, nr_inmatriculare, capacitate, status) VALUES (%s, %s, %s, %s)",
                        (int(dep_map[dep_s]), nr_i.strip(), int(cap), stat), fetch=False
                    ):
                        st.success("Vehicul adaugat.")
                        st.rerun()
        with c2:
            st.markdown("**Actualizeaza Status**")
            if df_veh is not None and not df_veh.empty:
                veh_map = dict(zip(df_veh["nr_inmatriculare"], df_veh["id_vehicul"]))
                with st.form("upd_veh"):
                    v_s = st.selectbox("Vehicul", list(veh_map.keys()))
                    n_s = st.selectbox("Status Nou", ["Activ", "In service", "Retras"])
                    if st.form_submit_button("Actualizeaza"):
                        if run_query("UPDATE Vehicule SET status = %s WHERE id_vehicul = %s", (n_s, int(veh_map[v_s])), fetch=False):
                            st.success("Status actualizat.")
                            st.rerun()
        with c3:
            st.markdown("**Sterge Vehicul**")
            if df_veh is not None and not df_veh.empty:
                with st.form("del_veh"):
                    v_d = st.selectbox("Vehicul de sters", list(veh_map.keys()), key="dv")
                    if st.form_submit_button("Sterge"):
                        if run_query("DELETE FROM Vehicule WHERE id_vehicul = %s", (int(veh_map[v_d]),), fetch=False):
                            st.success("Vehicul sters.")
                            st.rerun()

    with t_rev:
        st.subheader("Istoric Revizii Tehnice")
        df_rev = run_query("""
            SELECT r.id_revizie, v.nr_inmatriculare, r.data_revizie, r.tip_revizie, r.cost
            FROM Revizii r
            JOIN Vehicule v ON r.id_vehicul = v.id_vehicul
            ORDER BY r.data_revizie DESC
        """)
        if df_rev is not None:
            st.dataframe(df_rev, use_container_width=True)

        df_v = run_query("SELECT id_vehicul, nr_inmatriculare FROM Vehicule")
        if df_v is not None and not df_v.empty:
            vm = dict(zip(df_v["nr_inmatriculare"], df_v["id_vehicul"]))
            with st.form("add_rev"):
                vs = st.selectbox("Vehicul", list(vm.keys()))
                dr = st.date_input("Data revizie", value=date.today())
                tr = st.selectbox("Tip revizie", ["ITP Periodic", "Schimb ulei si filtre", "Reparatie sistem franare", "Revizie generala"])
                cost = st.number_input("Cost (RON)", min_value=0.0, value=500.0, step=50.0)
                if st.form_submit_button("Inregistreaza Revizie"):
                    if run_query(
                        "INSERT INTO Revizii (id_vehicul, data_revizie, tip_revizie, cost) VALUES (%s, %s, %s, %s)",
                        (int(vm[vs]), dr, tr, float(cost)), fetch=False
                    ):
                        st.success("Revizie inregistrata.")
                        st.rerun()

# ================= 3. PERSONAL VANZARI =================
elif rol == "Personal Vanzari":
    t_bil, t_cli, t_abo = st.tabs(["Emite Bilete", "Clienti", "Abonamente"])

    with t_bil:
        st.subheader("Bilete Emise")
        df_b = run_query("""
            SELECT b.id_bilet, r.indicativ_linie, c.data_ora_plecare, b.tip_bilet, b.pret
            FROM Bilete b
            JOIN Curse c ON b.id_cursa = c.id_cursa
            JOIN Rute r ON c.id_ruta = r.id_ruta
            ORDER BY b.id_bilet DESC
        """)
        if df_b is not None:
            st.dataframe(df_b, use_container_width=True)

        df_c = run_query("""
            SELECT c.id_cursa, CONCAT(r.indicativ_linie, ' - ', c.data_ora_plecare) AS info
            FROM Curse c JOIN Rute r ON c.id_ruta = r.id_ruta
        """)
        if df_c is not None and not df_c.empty:
            cm = dict(zip(df_c["info"], df_c["id_cursa"]))
            with st.form("add_bil"):
                cs = st.selectbox("Cursa", list(cm.keys()))
                tb = st.selectbox("Tip Bilet", ["Standard 1 calatorie", "Elev / Student 50%", "Bilet zi"])
                pb = st.number_input("Pret (RON)", min_value=0.0, value=3.0, step=0.5)
                if st.form_submit_button("Emite Bilet"):
                    if run_query("INSERT INTO Bilete (id_cursa, pret, tip_bilet) VALUES (%s, %s, %s)", (int(cm[cs]), float(pb), tb), fetch=False):
                        st.success("Bilet emis.")
                        st.rerun()

    with t_cli:
        st.subheader("Lista Clienti")
        df_cl = run_query("SELECT * FROM Clienti ORDER BY id_client DESC")
        if df_cl is not None:
            st.dataframe(df_cl, use_container_width=True)
        with st.form("add_cli"):
            nume_c = st.text_input("Nume Complet")
            cnp_c = st.text_input("CNP")
            email_c = st.text_input("Email")
            if st.form_submit_button("Inregistreaza Client") and nume_c.strip() and cnp_c.strip():
                if run_query("INSERT INTO Clienti (nume_complet, cnp, email) VALUES (%s, %s, %s)", (nume_c.strip(), cnp_c.strip(), email_c.strip()), fetch=False):
                    st.success("Client inregistrat.")
                    st.rerun()

    with t_abo:
        st.subheader("Abonamente")
        df_abo = run_query("""
            SELECT a.id_abonament, c.nume_complet, r.indicativ_linie, a.tip_abonament, a.pret, a.data_emitere, a.data_expirare
            FROM Abonamente a
            JOIN Clienti c ON a.id_client = c.id_client
            JOIN Rute r ON a.id_ruta = r.id_ruta
            ORDER BY a.id_abonament DESC
        """)
        if df_abo is not None:
            st.dataframe(df_abo, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Emite Abonament Nou**")
            df_cli = run_query("SELECT id_client, nume_complet FROM Clienti")
            df_rut = run_query("SELECT id_ruta, indicativ_linie FROM Rute")
            cli_map = dict(zip(df_cli["nume_complet"], df_cli["id_client"])) if df_cli is not None and not df_cli.empty else {}
            rut_map = dict(zip(df_rut["indicativ_linie"], df_rut["id_ruta"])) if df_rut is not None and not df_rut.empty else {}
            with st.form("add_abo"):
                client_sel = st.selectbox("Client", list(cli_map.keys()))
                ruta_sel = st.selectbox("Ruta", list(rut_map.keys()))
                tip_abo = st.selectbox("Tip Abonament", ["Standard Lunar", "Student Lunar", "Elev Lunar", "Pensionar Lunar"])
                pret_abo = st.number_input("Pret (RON)", min_value=0.0, value=90.0, step=5.0)
                d_emit = st.date_input("Data Emitere", value=date.today())
                d_exp = st.date_input("Data Expirare", value=date.today() + timedelta(days=30))
                if st.form_submit_button("Emite"):
                    if run_query(
                        "INSERT INTO Abonamente (id_client, id_ruta, tip_abonament, pret, data_emitere, data_expirare) VALUES (%s, %s, %s, %s, %s, %s)",
                        (int(cli_map[client_sel]), int(rut_map[ruta_sel]), tip_abo, float(pret_abo), d_emit, d_exp), fetch=False
                    ):
                        st.success("Abonament emis.")
                        st.rerun()
        with c2:
            st.markdown("**Prelungeste / Sterge Abonament**")
            if df_abo is not None and not df_abo.empty:
                abo_ids = df_abo["id_abonament"].tolist()
                with st.form("upd_abo"):
                    id_sel = st.selectbox("ID Abonament", abo_ids)
                    exp_nou = st.date_input("Noua Data Expirare", value=date.today() + timedelta(days=30))
                    if st.form_submit_button("Prelungeste"):
                        if run_query("UPDATE Abonamente SET data_expirare = %s WHERE id_abonament = %s", (exp_nou, int(id_sel)), fetch=False):
                            st.success("Abonament prelungit.")
                            st.rerun()

# ================= 4. MANAGER / ADMIN =================
elif rol == "Admin":
    t_fin, t_ment = st.tabs(["Rapoarte Financiare", "Costuri Mentenanta & Depouri"])

    with t_fin:
        st.subheader("Incasari Bilete pe Rute")
        df_b = run_query("""
            SELECT r.indicativ_linie, COUNT(b.id_bilet) AS bilete_vandute, COALESCE(SUM(b.pret), 0) AS incasari_bilete
            FROM Rute r
            LEFT JOIN Curse c ON r.id_ruta = c.id_ruta
            LEFT JOIN Bilete b ON c.id_cursa = b.id_cursa
            GROUP BY r.id_ruta, r.indicativ_linie
            ORDER BY incasari_bilete DESC
        """)
        if df_b is not None:
            st.dataframe(df_b, use_container_width=True)

        st.subheader("Incasari Abonamente pe Rute")
        df_a = run_query("""
            SELECT r.indicativ_linie, COUNT(ab.id_abonament) AS nr_abonamente, COALESCE(SUM(ab.pret), 0) AS venit_abonamente
            FROM Rute r
            LEFT JOIN Abonamente ab ON r.id_ruta = ab.id_ruta
            GROUP BY r.id_ruta, r.indicativ_linie
        """)
        if df_a is not None:
            st.dataframe(df_a, use_container_width=True)

    with t_ment:
        st.subheader("Costuri Revizii pe Vehicul")
        df_m = run_query("""
            SELECT v.nr_inmatriculare, COUNT(rev.id_revizie) AS nr_revizii, COALESCE(SUM(rev.cost), 0) AS cost_total
            FROM Vehicule v
            LEFT JOIN Revizii rev ON v.id_vehicul = rev.id_vehicul
            GROUP BY v.id_vehicul, v.nr_inmatriculare
            ORDER BY cost_total DESC
        """)
        if df_m is not None:
            st.dataframe(df_m, use_container_width=True)

        st.subheader("Grad de Ocupare Depouri")
        df_d = run_query("""
            SELECT d.nume_depou, COUNT(v.id_vehicul) AS nr_vehicule, d.capacitate_maxima
            FROM Depouri d
            LEFT JOIN Vehicule v ON d.id_depou = v.id_depou
            GROUP BY d.id_depou, d.nume_depou, d.capacitate_maxima
        """)
        if df_d is not None:
            st.dataframe(df_d, use_container_width=True)