# Tích hợp API xuất Hóa đơn điện tử tự động (SInvoice, meInvoice, VNPT)

> **Nhóm chuyên môn:** Tích hợp Web/App & Fintech Việt Nam | **Kho độc lập:** `vbc-official/fnt-einvoice-api-sinvoice-meinvoice` | **Giấy phép:** MIT

Thiết kế luồng tích hợp xuất Hóa đơn điện tử (HĐĐT) tự động theo Nghị định 123/2020/NĐ-CP và Thông tư 78/2021/TT-BTC qua API của Viettel SInvoice, MISA meInvoice hoặc VNPT-Invoice.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Tích hợp API xuất Hóa đơn điện tử tự động (SInvoice, meInvoice, VNPT)** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Hệ thống bán hàng, POS, SaaS hoặc sàn TMĐT cần tự động phát hành hóa đơn điện tử ngay sau khi đơn hàng thanh toán thành công.
- Cần xuất hóa đơn có mã của cơ quan thuế, đồng bộ số hóa đơn, ký hiệu, mã tra cứu và file PDF/XML về hệ thống quản trị.
- Cần xử lý các nghiệp vụ điều chỉnh, thay thế hoặc hủy hóa đơn điện tử khi khách trả hàng/hoàn tiền.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `fnt-einvoice-api-sinvoice-meinvoice` để thực hiện: Tích hợp API xuất Hóa đơn điện tử tự động (SInvoice, meInvoice, VNPT)."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Tích hợp API xuất Hóa đơn điện tử tự động (SInvoice, meInvoice, VNPT)."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Tích hợp API xuất Hóa đơn điện tử tự động (SInvoice, meInvoice, VNPT)."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Nghị định 123/2020/NĐ-CP (và Nghị định 70/2025/NĐ-CP sửa đổi, bổ sung) quy định về hóa đơn, chứng từ điện tử.
- Thông tư 78/2021/TT-BTC (và Thông tư 32/2025/TT-BTC) hướng dẫn thực hiện một số điều của Luật Quản lý thuế và Nghị định 123/2020/NĐ-CP.
- Chuẩn dữ liệu XML hóa đơn điện tử theo Quyết định 1450/QĐ-TCT của Tổng cục Thuế.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Tài khoản API nhà cung cấp HĐĐT** | Nhà cung cấp (MISA meInvoice, Viettel SInvoice, VNPT), AppId/Username, Password/Secret, MST đơn vị bán và ký hiệu mẫu hóa đơn (ví dụ 1C26TAA). |
| **Thông tin chữ ký số (HSM / USB Token)** | Cấu hình ký số tập trung qua HSM hoặc Cloud CA để hệ thống tự động ký phát hành 24/7 không cần cắm USB Token. |
| **Thông tin người mua hàng** | Tên đơn vị/người mua, Mã số thuế (nếu xuất công ty), địa chỉ, email nhận hóa đơn hoặc CCCD/định danh theo quy định mới. |
| **Chi tiết hàng hóa & thuế suất** | Danh sách dòng hàng (tên, ĐVT, số lượng, đơn giá trước thuế), mức thuế suất GTGT (0%, 5%, 8%, 10%, KCT) và tổng tiền thanh toán. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Tài khoản API nhà cung cấp HĐĐT": "<Nhà cung cấp (MISA meInvoice, Viettel SInvoice, >",
  "Thông tin chữ ký số (HSM / USB Token)": "<Cấu hình ký số tập trung qua HSM hoặc Cloud CA đ>",
  "Thông tin người mua hàng": "<Tên đơn vị/người mua, Mã số thuế (nếu xuất công >",
  "Chi tiết hàng hóa & thuế suất": "<Danh sách dòng hàng (tên, ĐVT, số lượng, đơn giá>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Chuẩn hóa dữ liệu tính tiền và thuế suất GTGT
  - Tách rõ đơn giá trước thuế, tiền thuế GTGT từng dòng và tổng tiền thanh toán; xử lý làm tròn tiền VND theo đúng chuẩn nhà cung cấp HĐĐT để không lệch 1 đồng.
  - Kiểm tra định dạng Mã số thuế người mua (10 hoặc 13 số) trước khi gửi API; nếu khách lẻ không lấy hóa đơn công ty thì điền 'Khách lẻ không cung cấp thông tin' theo quy định.

### Bước 2: Xác thực và quản lý Token phiên làm việc
  - Xây dựng cơ chế lấy và cache Access Token (JWT/Bearer) của SInvoice, meInvoice hoặc VNPT, tự động làm mới trước khi hết hạn.
  - Lưu trữ riêng biệt cấu hình cho môi trường Test/Demo và Production để tuyệt đối không xuất nhầm hóa đơn thật khi kiểm thử.

### Bước 3: Gửi yêu cầu lập và ký phát hành hóa đơn (HSM)
  - Gắn transactionID / refID duy nhất cho mỗi đơn hàng để nhà cung cấp HĐĐT chặn phát hành trùng nếu API bị retry.
  - Gọi API tạo nháp hoặc phát hành trực tiếp có ký số HSM; xử lý trạng thái chờ cơ quan thuế cấp mã (nếu hóa đơn có mã).

### Bước 4: Đồng bộ kết quả, tải PDF/XML và gửi cho khách hàng
  - Lưu lại Số hóa đơn (invoiceNo), Ký hiệu (series), Mã tra cứu (transactionCode), Mã cơ quan thuế và đường dẫn tải PDF/XML.
  - Đẩy tác vụ gửi email hoặc link tải PDF hóa đơn qua Zalo ZNS cho khách hàng.

### Bước 5: Hỗ trợ nghiệp vụ điều chỉnh, thay thế và hủy hóa đơn
  - Khi đơn hàng hoàn/hủy sau khi đã xuất hóa đơn, tuyệt đối không xóa bản ghi cũ mà lập hóa đơn điều chỉnh giảm hoặc hóa đơn thay thế kèm biên bản thỏa thuận.
  - Lưu vết liên kết giữa hóa đơn gốc và hóa đơn điều chỉnh/thay thế để phục vụ quyết toán thuế cuối kỳ.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Kiểm tra cân đối từng dòng: LineAmount = Round(Quantity * UnitPrice); VatAmount = Round(LineAmount * VatRate); Total = Sum(LineAmount) + Sum(VatAmount).
- Mỗi đơn hàng xuất hóa đơn bắt buộc gắn 1 idempotency key (refID/transactionID) duy nhất để chống xuất trùng 2 số hóa đơn cho 1 giao dịch.
- Hóa đơn đã cấp mã cơ quan thuế không được phép tự ý sửa trực tiếp; mọi sai sót phải xử lý qua thông báo 04/SS-HĐĐT hoặc hóa đơn điều chỉnh/thay thế.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Tính tổng tiền từ giá đã bao gồm VAT rồi chia ngược lại dẫn đến sai số làm tròn 1-2 VND khiến API nhà cung cấp từ chối.
- [!] Không truyền refID chống trùng nên khi mạng timeout và worker retry làm phát sinh 2 hóa đơn thật cho cùng 1 đơn hàng.
- [!] Dùng nhầm ký hiệu mẫu số hóa đơn năm cũ (ví dụ năm 2025) khi đã bước sang năm tài chính mới (2026).

### Checklist đầu ra bắt buộc
- [ ] EInvoiceService hỗ trợ tối thiểu 1 nhà cung cấp chính (SInvoice / meInvoice / VNPT) với giao diện chuẩn hóa.
- [ ] Hàm kiểm tra làm tròn thuế GTGT và validate MST trước khi gọi API.
- [ ] Hàng đợi bất đồng bộ phát hành hóa đơn có retry và lưu trữ file PDF/XML.
- [ ] Quy trình xử lý hóa đơn điều chỉnh/thay thế khi phát sinh hoàn trả đơn hàng.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/fnt-einvoice-api-sinvoice-meinvoice.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\fnt-einvoice-api-sinvoice-meinvoice` (Windows) hoặc `~/.gemini/config/plugins/fnt-einvoice-api-sinvoice-meinvoice` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/fnt-einvoice-api-sinvoice-meinvoice/` vào `.agents/skills/fnt-einvoice-api-sinvoice-meinvoice` hoặc `.claude/skills/fnt-einvoice-api-sinvoice-meinvoice`.

### Cấu trúc tệp trong Repository
```text
fnt-einvoice-api-sinvoice-meinvoice/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/fnt-einvoice-api-sinvoice-meinvoice/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
