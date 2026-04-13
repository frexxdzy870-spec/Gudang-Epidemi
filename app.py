import streamlit as st
import pandas as pd
import os
from datetime import datetime
from PIL import Image
import base64

# Konfigurasi Halaman
st.set_page_config(
    page_title="Gudang Coffeeshop",
    page_icon="☕",
    layout="centered",
    initial_sidebar_state="expanded"
)

# --- FUNGSI BIAR LOGO TENGAH (FIX) ---
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def display_centered_logo(file_path, width=80):
    try:
        bin_str = get_base64_of_bin_file(file_path)
        # HTML & CSS buat maksa gambar ke tengah (Center)
        st.markdown(
            f"""
            <div style="display: flex; justify-content: center; margin-bottom: 10px;">
                <img src="data:image/jpeg;base64,{bin_str}" width="{width}">
            </div>
            """,
            unsafe_allow_html=True
        )
    except:
        st.write("Logo tidak ditemukan")

DB_FILE = "inventaris_gudang.csv"
LOGO_FILE = "458630371_496384856460695_7166325097110089328_n.jpg"

def load_data():
    if os.path.exists(DB_FILE):
        df = pd.read_csv(DB_FILE)
        df["Jumlah"] = pd.to_numeric(df["Jumlah"])
        return df
    return pd.DataFrame(columns=["Waktu", "User", "Jenis Transaksi", "Nama Barang", "Jumlah", "Satuan"])

def save_data(df):
    df.to_csv(DB_FILE, index=False)

# --- CSS CUSTOM ---
st.markdown("""
    <style>
    /* Menengahkan logo di Sidebar */
    [data-testid="stSidebar"] [data-testid="stImage"] {
        display: flex;
        justify-content: center;
    }
    .stButton>button { width: 100%; border-radius: 12px; font-weight: bold; }
    .stTabs [data-baseweb="tab"] { background-color: rgba(255, 255, 255, 0.05); border-radius: 10px 10px 0px 0px; }
    </style>
    """, unsafe_allow_html=True)

# --- LOGIN ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['role'] = None

if not st.session_state['logged_in']:
    # LOGO TENGAH DI LOGIN (Ukuran 80px)
    display_centered_logo(LOGO_FILE, width=80)
    
    st.markdown("<h3 style='text-align: center;'>Login Sistem</h3>", unsafe_allow_html=True)
    
    role_selection = st.selectbox("Siapa Anda?", ["Staff Shift 1", "Staff Shift 2", "Owner"])
    password = st.text_input(f"Password {role_selection}", type="password")
    
    if st.button("Masuk"):
        if (role_selection == "Owner" and password == "owner123") or \
           (role_selection == "Staff Shift 1" and password == "staff1") or \
           (role_selection == "Staff Shift 2" and password == "staff2"):
            st.session_state['logged_in'] = True
            st.session_state['role'] = role_selection
            st.rerun()
        else:
            st.error("Password salah!")

# --- APLIKASI UTAMA ---
else:
    # LOGO TENGAH DI SIDEBAR (Ukuran 80px)
    st.sidebar.markdown("<div style='margin-bottom: -30px;'></div>", unsafe_allow_html=True)
    with st.sidebar:
        display_centered_logo(LOGO_FILE, width=80)
    
    st.sidebar.markdown(f"<p style='text-align: center; color: gray;'>{st.session_state['role']}</p>", unsafe_allow_html=True)
    st.sidebar.divider()
    
    st.title("📦 Gudang")
    
    menu = ["➕ Masuk", "➖ Keluar", "📊 Stok", "📜 Riwayat"]
    tab_masuk, tab_keluar, tab_stok, tab_riwayat = st.tabs(menu)
    df = load_data()

    # --- INPUT MASUK ---
    with tab_masuk:
        with st.form("form_masuk", clear_on_submit=True):
            nama_barang = st.text_input("Nama Barang")
            c1, c2 = st.columns(2)
            with c1:
                jumlah = st.number_input("Jumlah", min_value=0.1, step=0.1)
            with c2:
                satuan = st.selectbox("Satuan", ["pcs", "kg", "box"])
            
            if st.form_submit_button("Simpan"):
                if nama_barang:
                    new_data = {
                        "Waktu": datetime.now().strftime("%d/%m %H:%M"),
                        "User": st.session_state['role'],
                        "Jenis Transaksi": "MASUK",
                        "Nama Barang": nama_barang.strip().upper(),
                        "Jumlah": jumlah,
                        "Satuan": satuan
                    }
                    df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                    save_data(df)
                    st.success("Tersimpan!")
                    st.rerun()

    # --- INPUT KELUAR ---
    with tab_keluar:
        df_calc = df.copy()
        if not df_calc.empty:
            df_calc['Adj'] = df_calc.apply(lambda x: x['Jumlah'] if x['Jenis Transaksi'] == 'MASUK' else -x['Jumlah'], axis=1)
            summary = df_calc.groupby(['Nama Barang', 'Satuan'])['Adj'].sum().reset_index()
            tersedia = summary[summary['Adj'] > 0]['Nama Barang'].unique()

            if len(tersedia) > 0:
                with st.form("form_keluar", clear_on_submit=True):
                    nama_keluar = st.selectbox("Pilih Barang", tersedia)
                    stok_max = summary[summary['Nama Barang'] == nama_keluar]['Adj'].iloc[0]
                    satuan_def = summary[summary['Nama Barang'] == nama_keluar]['Satuan'].iloc[0]
                    
                    st.write(f"Stok: **{stok_max} {satuan_def}**")
                    jumlah_keluar = st.number_input("Jumlah Keluar", min_value=0.1, max_value=float(stok_max), step=0.1)
                    
                    if st.form_submit_button("Catat Keluar"):
                        new_data = {
                            "Waktu": datetime.now().strftime("%d/%m %H:%M"),
                            "User": st.session_state['role'],
                            "Jenis Transaksi": "KELUAR",
                            "Nama Barang": nama_keluar,
                            "Jumlah": jumlah_keluar,
                            "Satuan": satuan_def
                        }
                        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                        save_data(df)
                        st.success("Tercatat!")
                        st.rerun()
            else:
                st.info("Stok habis.")
        else:
            st.info("Gudang kosong.")

    # --- TAB STOK & RIWAYAT ---
    with tab_stok:
        if not df.empty:
            df['Hitung'] = df.apply(lambda x: x['Jumlah'] if x['Jenis Transaksi'] == 'MASUK' else -x['Jumlah'], axis=1)
            stok_final = df.groupby(['Nama Barang', 'Satuan'])['Hitung'].sum().reset_index()
            st.dataframe(stok_final, use_container_width=True, hide_index=True)

    with tab_riwayat:
        if not df.empty:
            st.dataframe(df.sort_index(ascending=False), use_container_width=True, hide_index=True)
            if st.session_state['role'] == "Owner":
                if st.button("Reset Semua Data"):
                    save_data(pd.DataFrame(columns=["Waktu", "User", "Jenis Transaksi", "Nama Barang", "Jumlah", "Satuan"]))
                    st.rerun()

    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.rerun()