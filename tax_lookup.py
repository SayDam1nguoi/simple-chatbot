import requests
from bs4 import BeautifulSoup
import json
import sys
import time

class TaxLookup:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        }
        self.base_url = "https://infocom.vn"
    
    def search_by_tax_code(self, tax_code, branch_code=None):
        """
        Tìm kiếm thông tin doanh nghiệp theo mã số thuế từ infocom.vn
        tax_code: Mã số thuế chính (10 chữ số)
        branch_code: Mã chi nhánh (3 chữ số) - optional
        """
        try:
            # Nếu có mã chi nhánh, tìm kiếm với cả mã chi nhánh
            search_query = f"{tax_code}-{branch_code}" if branch_code else tax_code
            print(f"Đang tìm kiếm: {search_query}")
            
            # Bước 1: Truy cập trang search
            search_url = f"{self.base_url}/search?q={search_query}"
            response = requests.get(search_url, headers=self.headers, timeout=15)
            
            if response.status_code != 200:
                return {
                    'success': False,
                    'error': f'Lỗi kết nối trang search: HTTP {response.status_code}'
                }
            
            # Bước 2: Tìm tất cả các công ty trong kết quả tìm kiếm
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Tìm tất cả h2 (chứa tên công ty)
            all_h2 = soup.find_all('h2', class_='text-xl')
            if not all_h2:
                return {
                    'success': False,
                    'error': 'Không tìm thấy kết quả tìm kiếm'
                }
            
            # Tìm công ty có mã số thuế khớp chính xác
            company_link = None
            
            for h2 in all_h2:
                # Tìm thẻ chứa mã số thuế (thường là <li> với icon fa-id-card)
                parent_div = h2.find_parent('div')
                if parent_div:
                    # Tìm tất cả <li> trong parent
                    all_li = parent_div.find_all('li')
                    for li in all_li:
                        icon = li.find('i', class_=lambda x: x and 'fa-id-card' in str(x))
                        if icon:
                            # Lấy text mã số thuế
                            li_text = li.get_text().strip()
                            # So sánh với search_query
                            if search_query in li_text or li_text.endswith(search_query):
                                # Tìm thấy! Lấy link
                                a_tag = h2.find('a')
                                if a_tag and 'href' in a_tag.attrs:
                                    company_link = f"{self.base_url}{a_tag['href']}"
                                    break
                
                if company_link:
                    break
            
            # Nếu không tìm thấy khớp chính xác, lấy kết quả đầu tiên
            if not company_link:
                h2 = all_h2[0]
                a_tag = h2.find('a')
                if not a_tag or 'href' not in a_tag.attrs:
                    return {
                        'success': False,
                        'error': 'Không tìm thấy link công ty'
                    }
                company_link = f"{self.base_url}{a_tag['href']}"
            
            print(f"Đang truy cập: {company_link}")
            
            detail_response = requests.get(company_link, headers=self.headers, timeout=15)
            if detail_response.status_code != 200:
                return {
                    'success': False,
                    'error': f'Lỗi kết nối trang detail: HTTP {detail_response.status_code}'
                }
            
            # Bước 3: Parse dữ liệu từ trang detail
            detail_soup = BeautifulSoup(detail_response.text, 'html.parser')
            company_data = self._parse_detail_page(detail_soup, tax_code, company_link, branch_code)
            
            return company_data
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Lỗi: {str(e)}'
            }
    
    def _parse_detail_page(self, soup, tax_code, company_url, branch_code=None):
        """
        Parse dữ liệu từ trang chi tiết công ty
        """
        try:
            # Tạo mã số thuế đầy đủ
            full_tax_code = f"{tax_code}-{branch_code}" if branch_code else tax_code
            
            company_data = {
                'success': True,
                'ten_cong_ty': None,
                'ma_so_thue': full_tax_code,
                'ma_so_thue_chinh': tax_code,
                'ma_chi_nhanh': branch_code,
                'dia_chi': None,
                'ten_quoc_te': None,
                'ten_viet_tat': None,
                'dai_dien_phap_luat': None,
                'ngay_thanh_lap': None,
                'tinh_trang_hoat_dong': None,
                'loai_hinh_phap_ly': None,
                'ma_nganh_nghe_chinh': None,
                'toan_bo_ma_nganh': [],  # Tất cả mã ngành
                'url': company_url
            }
            
            # Lấy tên công ty (thường trong h1 hoặc h2)
            title = soup.find('h1') or soup.find('h2')
            if title:
                company_data['ten_cong_ty'] = title.get_text().strip()
            
            # === Lấy thông tin từ các icon (trên bảng) ===
            all_li = soup.find_all('li', class_=lambda x: x and 'flex' in x)
            
            for li in all_li:
                icon = li.find('i')
                if not icon:
                    continue
                
                icon_classes = icon.get('class', [])
                icon_class_str = ' '.join(icon_classes) if isinstance(icon_classes, list) else icon_classes
                
                # Địa chỉ
                if 'fa-map-marker-alt' in icon_class_str:
                    # Loại bỏ icon class từ text
                    li_text = li.get_text().strip()
                    company_data['dia_chi'] = li_text
            
            # === Lấy thông tin từ bảng "Thông tin chi tiết" ===
            # Tìm bảng thông tin
            table_rows = soup.find_all('tr')
            
            business_codes_list = []  # Lưu tất cả mã ngành
            first_business_code = None  # Mã ngành đầu tiên tìm thấy
            
            for idx, row in enumerate(table_rows):
                tds = row.find_all('td')
                if len(tds) >= 2:
                    label = tds[0].get_text().strip().lower()
                    value = tds[1].get_text().strip()
                    first_col = tds[0].get_text().strip()
                    
                    # Tên quốc tế
                    if 'tên quốc tế' in label or 'international' in label:
                        company_data['ten_quoc_te'] = value
                    
                    # Tên viết tắt
                    elif 'tên viết tắt' in label or 'short name' in label:
                        company_data['ten_viet_tat'] = value
                    
                    # Đại diện pháp luật
                    elif 'đại diện pháp luật' in label or 'legal representative' in label:
                        company_data['dai_dien_phap_luat'] = value
                    
                    # Ngày thành lập
                    elif 'ngày thành lập' in label or 'establishment' in label or 'founded' in label:
                        # Kiểm tra xem có phải là ngày hay không
                        if '/' in value or len(value) > 5:
                            company_data['ngay_thanh_lap'] = value
                    
                    # Tình trạng hoạt động
                    elif 'tình trạng' in label or 'status' in label:
                        company_data['tinh_trang_hoat_dong'] = value
                    
                    # Loại hình pháp lý
                    elif 'loại hình' in label or 'legal form' in label:
                        company_data['loai_hinh_phap_ly'] = value
                    
                    # Mã ngành nghề - kiểm tra cột đầu là mã (4 chữ số)
                    # Loại bỏ (CHÍNH) hoặc (Chính) trước khi check
                    first_col_clean = first_col.split('(')[0].strip() if first_col else ''
                    
                    if first_col_clean and first_col_clean[0].isdigit() and len(first_col_clean) <= 4:
                        # Đây là mã ngành
                        ma_nganh_text = first_col_clean
                        
                        # Lưu mã đầu tiên nếu chưa có
                        if first_business_code is None:
                            first_business_code = first_col_clean
                        
                        # Kiểm tra xem có "(CHÍNH)" hay "(Chính)" trong cột đầu
                        if '(CHÍNH)' in first_col or '(Chính)' in first_col:
                            # Đây là mã ngành chính
                            company_data['ma_nganh_nghe_chinh'] = first_col_clean
                            ma_nganh_text = first_col_clean + ' (CHÍNH)'
                        
                        # Không thêm trùng lặp
                        if ma_nganh_text not in business_codes_list:
                            business_codes_list.append(ma_nganh_text)
            
            # Nếu chưa có mã chính, lấy mã đầu tiên
            if not company_data['ma_nganh_nghe_chinh'] and first_business_code:
                company_data['ma_nganh_nghe_chinh'] = first_business_code
            
            # Lưu danh sách tất cả mã ngành
            company_data['toan_bo_ma_nganh'] = business_codes_list
            
            return company_data
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Lỗi phân tích trang detail: {str(e)}'
            }
    
    def _parse_company_div(self, div_element, tax_code):
        """
        Trích xuất dữ liệu công ty từ div element (cũ - không dùng)
        """
        try:
            # Lấy tên công ty từ h2 > a
            company_name = None
            h2 = div_element.find('h2')
            if h2:
                a_tag = h2.find('a')
                if a_tag:
                    # Lấy text cuối cùng (loại bỏ span số thứ tự)
                    text_parts = [str(s).strip() for s in a_tag.contents if isinstance(s, str)]
                    if text_parts:
                        company_name = text_parts[-1].strip()
                    else:
                        company_name = a_tag.get_text().strip()
            
            # Lấy các thông tin từ danh sách ul
            info_list = div_element.find('ul', class_='space-y-2')
            if not info_list:
                return {'success': False, 'error': 'Không tìm thấy danh sách thông tin'}
            
            list_items = info_list.find_all('li')
            
            address = None
            phone = None
            foundation_date = None
            url = None
            
            # Lặp qua các li để tìm thông tin
            for li in list_items:
                icon = li.find('i')
                if not icon:
                    continue
                
                # Kiểm tra loại icon
                icon_classes = icon.get('class', [])
                icon_class_str = ' '.join(icon_classes) if isinstance(icon_classes, list) else icon_classes
                
                # Tìm tất cả span trong li
                spans = li.find_all('span')
                if not spans:
                    continue
                
                # Lấy span cuối cùng (chứa dữ liệu)
                last_span = spans[-1] if spans else None
                if not last_span:
                    continue
                
                span_text = last_span.get_text().strip()
                
                # Địa chỉ
                if 'fa-map-marker-alt' in icon_class_str:
                    address = span_text
                
                # Mã số thuế
                elif 'fa-id-card' in icon_class_str:
                    pass  # Đã có từ parameter
                
                # Điện thoại
                elif 'fa-phone-alt' in icon_class_str:
                    phone = span_text
                
                # Ngày thành lập
                elif 'calendar' in icon_class_str.lower():
                    foundation_date = span_text
            
            # Lấy URL
            if h2:
                a_tag = h2.find('a')
                if a_tag and 'href' in a_tag.attrs:
                    url = f"https://infocom.vn{a_tag['href']}"
            
            return {
                'success': True,
                'ten_cong_ty': company_name,
                'ma_so_thue': tax_code,
                'dia_chi': address,
                'phone': phone,
                'ngay_thanh_lap': foundation_date,
                'url': url
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': f'Lỗi phân tích dữ liệu: {str(e)}'
            }

def main():
    if len(sys.argv) < 2:
        print("Cách sử dụng: python tax_lookup.py <mã_số_thuế>")
        print("Ví dụ: python tax_lookup.py 0110105710")
        sys.exit(1)
    
    tax_code = sys.argv[1]
    
    # Kiểm tra mã số thuế
    if not tax_code.isdigit() or len(tax_code) != 10:
        print("Lỗi: Mã số thuế phải gồm 10 chữ số")
        sys.exit(1)
    
    print(f"Đang tra cứu mã số thuế: {tax_code}...")
    print("-" * 60)
    
    lookup = TaxLookup()
    result = lookup.search_by_tax_code(tax_code)
    
    if result['success']:
        print("\n✓ Tìm thấy thông tin công ty:\n")
        print(f"Tên công ty: {result.get('ten_cong_ty', 'N/A')}")
        print(f"Mã số thuế: {result.get('ma_so_thue', 'N/A')}")
        print(f"Tên quốc tế: {result.get('ten_quoc_te', 'N/A')}")
        print(f"Tên viết tắt: {result.get('ten_viet_tat', 'N/A')}")
        print(f"Địa chỉ: {result.get('dia_chi', 'N/A')}")
        print(f"Đại diện pháp luật: {result.get('dai_dien_phap_luat', 'N/A')}")
        print(f"Ngày thành lập: {result.get('ngay_thanh_lap', 'N/A')}")
        print(f"Tình trạng hoạt động: {result.get('tinh_trang_hoat_dong', 'N/A')}")
        print(f"Loại hình pháp lý: {result.get('loai_hinh_phap_ly', 'N/A')}")
        print(f"Mã ngành nghề chính: {result.get('ma_nganh_nghe_chinh', 'N/A')}")
        
        # In toàn bộ mã ngành
        if result.get('toan_bo_ma_nganh'):
            print(f"Toàn bộ mã ngành: {', '.join(result.get('toan_bo_ma_nganh', []))}")
        
        print(f"\nURL: {result.get('url', 'N/A')}")
        
        # Lưu kết quả ra file JSON
        output_file = f"company_{tax_code}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Đã lưu kết quả vào file: {output_file}")
    else:
        print(f"\n✗ {result.get('error', 'Lỗi không xác định')}")
        sys.exit(1)

if __name__ == "__main__":
    main()
