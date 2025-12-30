import streamlit as st
import re
from tax_lookup import TaxLookup
from datetime import datetime

st.set_page_config(page_title="Tax Bot - Chatbot Tra cứu Mã Số Thuế", layout="centered", initial_sidebar_state="collapsed")

# CSS tùy chỉnh - Giống ChatGPT/Messenger
st.markdown("""
<style>
    /* Ẩn header mặc định của Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Ẩn icon copy link ở tiêu đề */
    h1 a {display: none;}
    h2 a {display: none;}
    h3 a {display: none;}
    
    /* Style cho input */
    .stTextInput > div > div > input {
        background-color: #ffffff;
        border: 2px solid #e5e5e5;
        border-radius: 24px;
        padding: 12px 20px;
        font-size: 15px;
        color: #000000 !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #007aff;
        box-shadow: 0 0 0 1px #007aff;
        color: #000000 !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #999999;
    }
    
    /* Container cho chat */
    .chat-container {
        max-width: 800px;
        margin: 0 auto;
        padding: 20px;
    }
    
    /* Wrapper cho mỗi tin nhắn */
    .message-wrapper {
        display: flex;
        margin: 16px 0;
        width: 100%;
        animation: fadeIn 0.3s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .bot-wrapper {
        justify-content: flex-start;
    }
    
    .user-wrapper {
        justify-content: flex-end;
    }
    
    /* Bubble tin nhắn */
    .chat-bubble {
        max-width: 65%;
        padding: 12px 18px;
        border-radius: 18px;
        word-wrap: break-word;
        line-height: 1.5;
        font-size: 15px;
    }
    
    .bot-message {
        background: linear-gradient(135deg, #e5e5ea 0%, #d1d1d6 100%);
        color: #000000;
        border-radius: 18px 18px 18px 4px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    
    .user-message {
        background: linear-gradient(135deg, #007aff 0%, #0051d5 100%);
        color: #ffffff;
        border-radius: 18px 18px 4px 18px;
        box-shadow: 0 1px 3px rgba(0,122,255,0.3);
    }
    
    /* Card thông tin công ty */
    .info-card {
        background: #ffffff;
        border: 1px solid #e5e5ea;
        border-radius: 16px;
        padding: 20px;
        margin: 12px 0;
        max-width: 70%;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    .info-title {
        font-size: 18px;
        font-weight: 700;
        color: #000;
        margin-bottom: 16px;
        padding-bottom: 12px;
        border-bottom: 2px solid #007aff;
    }
    
    .info-field {
        padding: 12px 0;
        border-bottom: 1px solid #f0f0f0;
    }
    
    .info-field:last-child {
        border-bottom: none;
    }
    
    .info-label {
        font-weight: 600;
        color: #666;
        font-size: 13px;
        margin-bottom: 4px;
    }
    
    .info-value {
        color: #000;
        font-size: 15px;
        line-height: 1.5;
    }
    
    .info-link {
        display: inline-block;
        margin-top: 12px;
        padding: 10px 20px;
        background: #007aff;
        color: white;
        text-decoration: none;
        border-radius: 8px;
        font-size: 14px;
        transition: background 0.2s;
    }
    
    .info-link:hover {
        background: #0051d5;
    }
    
    /* Button */
    .stButton > button {
        background-color: #ff3b30;
        color: white;
        border-radius: 20px;
        padding: 8px 20px;
        border: none;
        font-size: 14px;
    }
    
    .stButton > button:hover {
        background-color: #d62d22;
    }
</style>
""", unsafe_allow_html=True)

# Tiêu đề
st.title("🤖 Tax Bot")
st.markdown("**Tra cứu thông tin doanh nghiệp theo mã số thuế**")

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
    # Thêm tin nhắn chào mừng
    st.session_state.chat_history.append({
        'type': 'bot',
        'message': 'Xin chào! 👋 Tôi là Tax Bot. Bạn có thể gửi cho tôi mã số thuế (10 chữ số) hoặc hỏi "cho tôi thông tin công ty có mã số thuế là 0110105710" để tra cứu thông tin doanh nghiệp.',
        'data': None
    })

if 'processing' not in st.session_state:
    st.session_state.processing = False

# Container cho chat history
chat_container = st.container()

with chat_container:
    for item in st.session_state.chat_history:
        if item['type'] == 'user':
            # User message (bên phải, xanh)
            st.markdown(f"""
            <div class="message-wrapper user-wrapper">
                <div class="chat-bubble user-message">
                    {item['message']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        elif item['type'] == 'bot':
            # Bot message (bên trái, xám)
            st.markdown(f"""
            <div class="message-wrapper bot-wrapper">
                <div class="chat-bubble bot-message">
                    {item['message']}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Nếu có dữ liệu công ty, hiển thị thông tin
            if item['data']:
                result = item['data']
                
                # Tạo text thông tin công ty
                info_text = "📋 **Thông tin công ty**\n\n"
                
                # Tên công ty
                if result.get('ten_cong_ty'):
                    info_text += f"**Tên công ty:** {result.get('ten_cong_ty')}\n\n"
                
                # Mã số thuế (hiển thị đầy đủ với chi nhánh nếu có)
                if result.get('ma_so_thue'):
                    info_text += f"**Mã số thuế:** {result.get('ma_so_thue')}\n\n"
                
                # Mã chi nhánh (nếu có, hiển thị riêng)
                if result.get('ma_chi_nhanh'):
                    info_text += f"**Mã chi nhánh:** {result.get('ma_chi_nhanh')}\n\n"
                
                # Tên quốc tế
                if result.get('ten_quoc_te'):
                    info_text += f"**Tên quốc tế:** {result.get('ten_quoc_te')}\n\n"
                
                # Địa chỉ
                if result.get('dia_chi'):
                    info_text += f"**Địa chỉ:** {result.get('dia_chi')}\n\n"
                
                # Đại diện pháp luật
                if result.get('dai_dien_phap_luat'):
                    info_text += f"**Đại diện pháp luật:** {result.get('dai_dien_phap_luat')}\n\n"
                
                # Ngày thành lập
                if result.get('ngay_thanh_lap'):
                    info_text += f"**Ngày thành lập:** {result.get('ngay_thanh_lap')}\n\n"
                
                # Tình trạng hoạt động
                if result.get('tinh_trang_hoat_dong'):
                    info_text += f"**Tình trạng hoạt động:** {result.get('tinh_trang_hoat_dong')}\n\n"
                
                # Loại hình pháp lý
                if result.get('loai_hinh_phap_ly'):
                    info_text += f"**Loại hình pháp lý:** {result.get('loai_hinh_phap_ly')}\n\n"
                
                # Ngành nghề chính
                if result.get('ma_nganh_nghe_chinh'):
                    info_text += f"**Ngành nghề chính:** {result.get('ma_nganh_nghe_chinh')}\n\n"
                
                # Các ngành nghề khác
                if result.get('toan_bo_ma_nganh'):
                    # Lọc bỏ mã chính khỏi danh sách
                    ma_chinh = result.get('ma_nganh_nghe_chinh', '').split()[0] if result.get('ma_nganh_nghe_chinh') else ''
                    cac_nganh_khac = [ma for ma in result.get('toan_bo_ma_nganh', []) if not ma.startswith(ma_chinh) or '(CHÍNH)' not in ma]
                    
                    if cac_nganh_khac:
                        info_text += f"**Các ngành nghề khác:** {', '.join(cac_nganh_khac)}\n\n"
                
                # Link
                url = result.get('url', '#')
                info_text += f"🔗 [Xem chi tiết trên infocom.vn]({url})"
                
                # Hiển thị trong một message box
                st.info(info_text)
        
        elif item['type'] == 'loading':
            # Hiển thị loading message
            st.markdown(f"""
            <div class="message-wrapper bot-wrapper">
                <div class="chat-bubble bot-message">
                    {item['message']}
                </div>
            </div>
            """, unsafe_allow_html=True)

# Form để tránh auto-rerun
with st.form(key='chat_form', clear_on_submit=True):
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Nhập tin nhắn...",
            placeholder="Nhập mã số thuế hoặc câu hỏi...",
            label_visibility="collapsed",
            key="user_input_field"
        )
    
    with col2:
        submit_button = st.form_submit_button("Gửi", use_container_width=True)

# Xử lý khi submit
if submit_button and user_input and not st.session_state.processing:
    st.session_state.processing = True
    
    # Parse tax code từ input
    tax_code = None
    branch_code = None
    
    # Pattern 1: Mã 10 chữ số - 3 chữ số (chi nhánh) - ƯU TIÊN KIỂM TRA TRƯỚC
    if re.match(r'^\d{10}-\d{3}$', user_input):
        parts = user_input.split('-')
        tax_code = parts[0]
        branch_code = parts[1]
    
    # Pattern 2: Chỉ mã 10 chữ số (công ty chính)
    elif re.match(r'^\d{10}$', user_input):
        tax_code = user_input
        branch_code = None
    
    # Pattern 3: Tìm mã số thuế trong câu hỏi
    else:
        # Tìm dãy 10 chữ số có thể kèm 3 chữ số
        match = re.search(r'(\d{10})(?:-(\d{3}))?', user_input)
        if match:
            tax_code = match.group(1)
            branch_code = match.group(2)  # Có thể None nếu không có
    
    # Thêm tin nhắn user vào history
    st.session_state.chat_history.append({
        'type': 'user',
        'message': user_input,
        'data': None
    })
    
    # Thêm loading message
    st.session_state.chat_history.append({
        'type': 'loading',
        'message': '⏳ Đang tìm kiếm thông tin...',
        'data': None
    })
    
    # Rerun để hiển thị user message và loading
    st.rerun()

# Xử lý tìm kiếm nếu có loading message
if st.session_state.chat_history and st.session_state.chat_history[-1]['type'] == 'loading':
    # Lấy tin nhắn user trước loading
    user_message = None
    for i in range(len(st.session_state.chat_history) - 2, -1, -1):
        if st.session_state.chat_history[i]['type'] == 'user':
            user_message = st.session_state.chat_history[i]['message']
            break
    
    if user_message:
        # Parse lại tax code
        tax_code = None
        branch_code = None
        
        if re.match(r'^\d{10}-\d{3}$', user_message):
            parts = user_message.split('-')
            tax_code = parts[0]
            branch_code = parts[1]
        elif re.match(r'^\d{10}$', user_message):
            tax_code = user_message
            branch_code = None
        else:
            match = re.search(r'(\d{10})(?:-(\d{3}))?', user_message)
            if match:
                tax_code = match.group(1)
                branch_code = match.group(2)
        
        # Xóa loading message
        st.session_state.chat_history.pop()
        
        # Xử lý
        if tax_code:
            lookup = TaxLookup()
            result = lookup.search_by_tax_code(tax_code, branch_code)
            
            if result['success']:
                # Thêm tin nhắn bot vào history
                if branch_code:
                    st.session_state.chat_history.append({
                        'type': 'bot',
                        'message': f'✓ Tôi đã tìm thấy thông tin chi nhánh {branch_code} của công ty!',
                        'data': result
                    })
                else:
                    st.session_state.chat_history.append({
                        'type': 'bot',
                        'message': '✓ Tôi đã tìm thấy thông tin công ty!',
                        'data': result
                    })
            else:
                error_msg = result.get('error', 'Lỗi không xác định')
                st.session_state.chat_history.append({
                    'type': 'bot',
                    'message': f'✗ {error_msg}',
                    'data': None
                })
        else:
            st.session_state.chat_history.append({
                'type': 'bot',
                'message': '❌ Xin lỗi, tôi không tìm thấy mã số thuế trong câu hỏi của bạn. Vui lòng nhập mã số thuế 10 chữ số hoặc 10 chữ số-3 chữ số (chi nhánh).',
                'data': None
            })
        
        st.session_state.processing = False
        st.rerun()

# Nút xóa lịch sử
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if len(st.session_state.chat_history) > 1:
        if st.button("🗑️ Xóa lịch sử chat", use_container_width=True):
            st.session_state.chat_history = [{
                'type': 'bot',
                'message': 'Xin chào! 👋 Tôi là Tax Bot. Bạn có thể gửi cho tôi mã số thuế (10 chữ số) hoặc hỏi "cho tôi thông tin công ty có mã số thuế là 0110105710" để tra cứu thông tin doanh nghiệp.',
                'data': None
            }]
            st.rerun()

# Footer
st.markdown(
    f"""
    <div style='text-align: center; color: #888; font-size: 12px; padding: 20px 0;'>
    <p>Tax Bot - Chatbot Tra cứu Thông tin Doanh nghiệp</p>
    <p>Cập nhật: {datetime.now().strftime("%d/%m/%Y %H:%M")}</p>
    </div>
    """,
    unsafe_allow_html=True
)
