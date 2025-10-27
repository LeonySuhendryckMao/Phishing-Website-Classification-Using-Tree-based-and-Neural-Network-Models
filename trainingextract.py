import streamlit as st
import joblib

# ------------------------------------------------------------
# 1. Sidebar: Konfigurasi Model & Fitur
# ------------------------------------------------------------
st.sidebar.markdown("## ⚙️ Konfigurasi Model & Fitur")
st.sidebar.markdown("Pilih model dan lihat daftar fitur yang dipakai:")

# Dropdown untuk memilih model
model_name = st.sidebar.selectbox(
    label="Pilih Model:",
    options=["Decision Tree", "Random Forest", "XGBoost"]
)

# Expander untuk menampilkan daftar fitur yang dipakai
with st.sidebar.expander("📑 Daftar Fitur yang Dipakai", expanded=False):
    st.markdown(
        """
    - URL sangat panjang (> 100 karakter)  
    - Domain berupa IP (mis. `192.168.0.1`)  
    - Tidak menggunakan HTTPS (hanya `http://`)  
    - Banyak subdomain (lebih dari 2)  
    - Mengandung karakter obfuscated (`%`, `0x`, `\\x`)  
    - Rasio huruf rendah (banyak karakter non-alfabet)  
    """
    )

# ------------------------------------------------------------
# 2. Fungsi untuk memuat model (dijalankan sekali saja oleh Streamlit)
# ------------------------------------------------------------
@st.cache(allow_output_mutation=True)
def load_model(name):
    """
    Fungsi ini memuat model sesuai nama yang dipilih.
    Asumsikan Anda memiliki file joblib:
      - decision_tree_model_fix.pkl
      - random_forest_model.pkl
      - xgboost_model.pkl
    di folder yang sama dengan app.py.
    """
    if name == "Decision Tree":
        path = "D:/decision_tree_model_fix.pkl"
    elif name == "Random Forest":
        path = "D:/randomforest_phishing_model.pkl"
    else:  # XGBoost
        path = "D:/xgb_pipeline.pkl"

    model = joblib.load(path)
    return model

# Muat model sesuai pilihan
model = load_model(model_name)

# ------------------------------------------------------------
# 3. Area Utama: Judul, Input, dan About
# ------------------------------------------------------------
# Judul utama dengan icon gembok
st.markdown("## 🔒 Phishing URL Detector")
st.write("---")  # Garis pemisah horizontal

# Buat dua kolom: kiri untuk input, kanan untuk "About This App"
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### Masukkan URL untuk Dicek")
    input_url = st.text_input(
        label="URL:",
        placeholder="https://example.com"
    )
    cek_button = st.button("🔍 Check URL")

    # Jika tombol ditekan, lakukan prediksi
    if cek_button:
        if input_url.strip() == "":
            st.warning("⚠️ URL tidak boleh kosong.")
        else:
            try:
                # Ambil probabilitas kedua kelas: [prob_safe, prob_phishing]
                proba = model.predict_proba([input_url.strip()])[0]
                # Identifikasi index kelas. Asumsikan:
                #   kelas 0 = safe
                #   kelas 1 = phishing
                prob_safe = proba[0] * 100
                prob_phishing = proba[1] * 100

                # Prediksi kelas tertinggi
                pred = 1 if prob_phishing > prob_safe else 0

                # Tampilkan hasil dengan persentase
                if pred == 1:
                    st.error(f"⚠️ Model memprediksi: **PHISHING** ({prob_phishing:.2f}%)")
                    st.info(f"✅ Safe: {prob_safe:.2f}%")
                else:
                    st.success(f"✅ Model memprediksi: **SAFE** ({prob_safe:.2f}%)")
                    st.info(f"⚠️ Phishing: {prob_phishing:.2f}%")
            except AttributeError:
                # Jika model tidak support predict_proba
                st.error("❌ Model yang dipilih tidak mendukung probabilitas.")
                # Fallback: hanya tampilkan output .predict()
                pred_only = model.predict([input_url.strip()])[0]
                if pred_only == 1:
                    st.error("⚠️ Model memprediksi: **PHISHING**")
                else:
                    st.success("✅ Model memprediksi: **SAFE**")

with col2:
    st.markdown("### ℹ️ About This App")
    st.info(
        """
        Aplikasi ini mendeteksi apakah sebuah URL phishing atau aman,  
        menggunakan model Decision Tree / Random Forest / XGBoost  
        yang telah dilatih berdasarkan berbagai fitur ekstraksi URL.

        - Model sudah dioptimasi untuk dataset URL phishing vs safe.  
        - Fitur-fitur di atas membantu model mengambil keputusan.  
        - Hasil hanya untuk edukasi, bukan jaminan 100% akurat.  
        """
    )

st.write("")  # Spacer kecil
st.write("---")  # Garis pemisah bawah

# Footer: peringatan edukasi
st.markdown(
    "⚠️ **Aplikasi ini hanya untuk tujuan edukasi. Selalu verifikasi URL mencurigakan melalui kanal resmi.**",
    unsafe_allow_html=True
)
