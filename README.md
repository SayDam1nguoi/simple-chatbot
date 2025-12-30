# Tra cứu thông tin doanh nghiệp theo Mã số thuế

Script Python để tra cứu thông tin doanh nghiệp từ mã số thuế trên trang infocom.vn

## Cài đặt

1. Cài đặt Python 3.7 trở lên
2. Cài đặt các thư viện cần thiết:

```bash
pip install -r requirements.txt
```

## Cách sử dụng

```bash
python tax_lookup.py <mã_số_thuế>
```

Ví dụ:
```bash
python tax_lookup.py 0123456789
```

## Thông tin trả về

Script sẽ trả về các thông tin sau:
- Tên công ty
- Mã số thuế
- Tên quốc tế
- Tên viết tắt
- Địa chỉ
- Đại diện pháp luật
- Ngày thành lập
- Tình trạng hoạt động
- Loại hình pháp lý
- Mã ngành nghề chính
- Các mã ngành khác
- URL chi tiết công ty

Kết quả cũng được lưu vào file JSON với tên `company_<mã_số_thuế>.json`

## Lưu ý

- Mã số thuế phải gồm đúng 10 chữ số
- Cần kết nối internet để tra cứu
- Script tuân thủ robots.txt và sử dụng User-Agent hợp lệ
- Nên kiểm tra điều khoản sử dụng của infocom.vn trước khi sử dụng

## Ví dụ kết quả

```json
{
  "success": true,
  "ma_so_thue": "0123456789",
  "ten_cong_ty": "CÔNG TY CỔ PHẦN ABC",
  "ten_quoc_te": "ABC JOINT STOCK COMPANY",
  "ten_viet_tat": "ABC JSC",
  "dia_chi": "123 Đường ABC, Quận 1, TP.HCM",
  "dai_dien_phap_luat": "Nguyễn Văn A",
  "ngay_thanh_lap": "01/01/2020",
  "tinh_trang_hoat_dong": "Đang hoạt động",
  "loai_hinh_phap_ly": "Công ty cổ phần",
  "ma_nganh_nghe_chinh": "6201 - Lập trình máy vi tính",
  "cac_ma_nganh_khac": ["6202 - Tư vấn máy vi tính"],
  "url": "https://www.infocom.vn/company/0123456789"
}
```
