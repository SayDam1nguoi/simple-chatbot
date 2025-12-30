import streamlit as st
import json
from tax_lookup import TaxLookup
from datetime import datetime

st.set_page_config(page_title="Tra cứu Mã Số Thuế", layout="wide", initial_sidebar_state="collapsed")

# CSS tùy chỉnh
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 5px solid #1f77b4;
    }
    .success-text {
        color: #28a745;
        font-weight: bold;
    }
    .error-text {
        color: #dc3545;
        font-weight: bold;
    }
    .section-title {
        color: #1f77b4;
        font-size: 18px;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Tiêu đề
st.title("🔍 Tra cứu Thông tin Doanh nghiệp")
st.markdown("Nhập mã số thuế để lấy thông tin chi tiết từ infocom.vn")
st.markdown("**Mã số thuế:** 10 chữ số hoặc 10 chữ số - 3 chữ số (chi nhánh)")

# Cột nhập liệu
col1, col2 = st.columns([3, 1])

with col1:
    tax_code = st.text_input(
        "Mã số thuế",
        placeholder="Ví dụ: 0110105710 hoặc 0110105710-001",
        label_visibility="collapsed"
    )

with col2:
    search_btn = st.button("🔎 Tìm kiếm", use_container_width=True, type="primary")

# Xử lý tìm kiếm
if search_btn:
    if not tax_code:
        st.error("❌ Vui lòng nhập mã số thuế")
    else:
        # Kiểm tra format
        branch_code = None
        main_tax_code = tax_code
        
        # Nếu có dấu gạch ngang = mã chi nhánh
        if '-' in tax_code:
            parts = tax_code.split('-')
            if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
                st.error("❌ Format không đúng. Vui lòng dùng: 0110105710 hoặc 0110105710-001")
            elif len(parts[0]) != 10 or len(parts[1]) != 3:
                st.error("❌ Mã số thuế phải gồm 10 chữ số, mã chi nhánh 3 chữ số")
            else:
                main_tax_code = parts[0]
                branch_code = parts[1]
        elif not tax_code.isdigit() or len(tax_code) != 10:
            st.error("❌ Mã số thuế phải gồm 10 chữ số")
        else:
            main_tax_code = tax_code
        
        if main_tax_code and len(main_tax_code) == 10:
            with st.spinner("⏳ Đang tìm kiếm..."):
                lookup = TaxLookup()
                result = lookup.search_by_tax_code(main_tax_code)
            
            if result['success']:
                # Lưu mã chi nhánh nếu có
                if branch_code:
                    result['ma_chi_nhanh'] = branch_code
                
                st.markdown('<p class="success-text">✓ Tìm thấy thông tin công ty</p>', unsafe_allow_html=True)
                
                # Lưu result vào session state để hiển thị các lần sau
                st.session_state.last_result = result
                st.session_state.last_search_time = datetime.now()
            else:
                st.error(f"❌ {result.get('error', 'Lỗi không xác định')}")

# Hiển thị kết quả nếu có
if 'last_result' in st.session_state:
    result = st.session_state.last_result
    
    if result['success']:
        # Thông tin cơ bản
        st.markdown("### 📋 Thông tin cơ bản")
        
        # Tên công ty
        st.markdown("**Tên công ty**")
        st.write(result.get('ten_cong_ty', 'N/A'))
        st.divider()
        
        # Mã số thuế
        st.markdown("**Mã số thuế**")
        mst_display = result.get('ma_so_thue', 'N/A')
        if result.get('ma_chi_nhanh'):
            mst_display += f" - {result.get('ma_chi_nhanh')}"
        st.write(mst_display)
        st.divider()
        
        # Mã chi nhánh (nếu có)
        if result.get('ma_chi_nhanh'):
            st.markdown("**Mã chi nhánh**")
            st.write(result.get('ma_chi_nhanh'))
            st.divider()
        
        # Tên quốc tế
        st.markdown("**Tên quốc tế**")
        st.write(result.get('ten_quoc_te', 'N/A'))
        st.divider()
        
        # Tên viết tắt
        st.markdown("**Tên viết tắt**")
        st.write(result.get('ten_viet_tat', 'N/A'))
        st.divider()
        
        # Ngày thành lập
        st.markdown("**Ngày thành lập**")
        st.write(result.get('ngay_thanh_lap', 'N/A'))
        st.divider()
        
        # Tình trạng hoạt động
        st.markdown("**Tình trạng hoạt động**")
        st.write(result.get('tinh_trang_hoat_dong', 'N/A'))
        st.divider()
        
        # Loại hình pháp lý
        st.markdown("**Loại hình pháp lý**")
        st.write(result.get('loai_hinh_phap_ly', 'N/A'))
        st.divider()
        
        # Thông tin chi tiết
        st.markdown("### 📍 Thông tin chi tiết")
        
        # Địa chỉ
        st.markdown("**Địa chỉ**")
        st.write(result.get('dia_chi', 'N/A'))
        st.divider()
        
        # Đại diện pháp luật
        st.markdown("**Đại diện pháp luật**")
        st.write(result.get('dai_dien_phap_luat', 'N/A'))
        st.divider()
        
        # Mã ngành
        st.markdown("### 🏢 Thông tin ngành nghề")
        
        # Mã ngành chính
        st.markdown("**Mã ngành chính**")
        st.write(result.get('ma_nganh_nghe_chinh', 'N/A'))
        st.divider()
        
        # Toàn bộ mã ngành
        st.markdown("**Toàn bộ mã ngành**")
        if result.get('toan_bo_ma_nganh'):
            all_codes = ", ".join(result.get('toan_bo_ma_nganh', []))
            st.write(all_codes)
        else:
            st.write('N/A')
        st.divider()
        
        # Liên kết
        st.markdown("### 🔗 Liên kết")
        url = result.get('url', '#')
        st.markdown(f"[Xem chi tiết trên infocom.vn]({url})")
        st.divider()
        
        # Hiển thị JSON (tùy chọn)
        with st.expander("📋 Xem JSON"):
            st.json(result)

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #888; font-size: 12px;'>
    <p>Tra cứu thông tin doanh nghiệp từ infocom.vn • Cập nhật: """ + datetime.now().strftime("%d/%m/%Y %H:%M") + """</p>
    </div>
    """,
    unsafe_allow_html=True
)
