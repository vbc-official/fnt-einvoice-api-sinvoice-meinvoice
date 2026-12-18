#!/usr/bin/env python3
"""Python runner and input validator for fnt-einvoice-api-sinvoice-meinvoice."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "407",
  "slug": "fnt-einvoice-api-sinvoice-meinvoice",
  "title": "Tích hợp API xuất Hóa đơn điện tử tự động (SInvoice, meInvoice, VNPT)",
  "description": "Thiết kế luồng tích hợp xuất Hóa đơn điện tử (HĐĐT) tự động theo Nghị định 123/2020/NĐ-CP và Thông tư 78/2021/TT-BTC qua API của Viettel SInvoice, MISA meInvoice hoặc VNPT-Invoice.",
  "category": "Tích hợp Web/App & Fintech Việt Nam",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Tài khoản API nhà cung cấp HĐĐT",
      "detail": "Nhà cung cấp (MISA meInvoice, Viettel SInvoice, VNPT), AppId/Username, Password/Secret, MST đơn vị bán và ký hiệu mẫu hóa đơn (ví dụ 1C26TAA)."
    },
    {
      "field": "Thông tin chữ ký số (HSM / USB Token)",
      "detail": "Cấu hình ký số tập trung qua HSM hoặc Cloud CA để hệ thống tự động ký phát hành 24/7 không cần cắm USB Token."
    },
    {
      "field": "Thông tin người mua hàng",
      "detail": "Tên đơn vị/người mua, Mã số thuế (nếu xuất công ty), địa chỉ, email nhận hóa đơn hoặc CCCD/định danh theo quy định mới."
    },
    {
      "field": "Chi tiết hàng hóa & thuế suất",
      "detail": "Danh sách dòng hàng (tên, ĐVT, số lượng, đơn giá trước thuế), mức thuế suất GTGT (0%, 5%, 8%, 10%, KCT) và tổng tiền thanh toán."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Chuẩn hóa dữ liệu tính tiền và thuế suất GTGT",
      "actions": [
        "Tách rõ đơn giá trước thuế, tiền thuế GTGT từng dòng và tổng tiền thanh toán; xử lý làm tròn tiền VND theo đúng chuẩn nhà cung cấp HĐĐT để không lệch 1 đồng.",
        "Kiểm tra định dạng Mã số thuế người mua (10 hoặc 13 số) trước khi gửi API; nếu khách lẻ không lấy hóa đơn công ty thì điền 'Khách lẻ không cung cấp thông tin' theo quy định."
      ]
    },
    {
      "stepTitle": "Xác thực và quản lý Token phiên làm việc",
      "actions": [
        "Xây dựng cơ chế lấy và cache Access Token (JWT/Bearer) của SInvoice, meInvoice hoặc VNPT, tự động làm mới trước khi hết hạn.",
        "Lưu trữ riêng biệt cấu hình cho môi trường Test/Demo và Production để tuyệt đối không xuất nhầm hóa đơn thật khi kiểm thử."
      ]
    },
    {
      "stepTitle": "Gửi yêu cầu lập và ký phát hành hóa đơn (HSM)",
      "actions": [
        "Gắn transactionID / refID duy nhất cho mỗi đơn hàng để nhà cung cấp HĐĐT chặn phát hành trùng nếu API bị retry.",
        "Gọi API tạo nháp hoặc phát hành trực tiếp có ký số HSM; xử lý trạng thái chờ cơ quan thuế cấp mã (nếu hóa đơn có mã)."
      ]
    },
    {
      "stepTitle": "Đồng bộ kết quả, tải PDF/XML và gửi cho khách hàng",
      "actions": [
        "Lưu lại Số hóa đơn (invoiceNo), Ký hiệu (series), Mã tra cứu (transactionCode), Mã cơ quan thuế và đường dẫn tải PDF/XML.",
        "Đẩy tác vụ gửi email hoặc link tải PDF hóa đơn qua Zalo ZNS cho khách hàng."
      ]
    },
    {
      "stepTitle": "Hỗ trợ nghiệp vụ điều chỉnh, thay thế và hủy hóa đơn",
      "actions": [
        "Khi đơn hàng hoàn/hủy sau khi đã xuất hóa đơn, tuyệt đối không xóa bản ghi cũ mà lập hóa đơn điều chỉnh giảm hoặc hóa đơn thay thế kèm biên bản thỏa thuận.",
        "Lưu vết liên kết giữa hóa đơn gốc và hóa đơn điều chỉnh/thay thế để phục vụ quyết toán thuế cuối kỳ."
      ]
    }
  ],
  "rules": [
    "Kiểm tra cân đối từng dòng: LineAmount = Round(Quantity * UnitPrice); VatAmount = Round(LineAmount * VatRate); Total = Sum(LineAmount) + Sum(VatAmount).",
    "Mỗi đơn hàng xuất hóa đơn bắt buộc gắn 1 idempotency key (refID/transactionID) duy nhất để chống xuất trùng 2 số hóa đơn cho 1 giao dịch.",
    "Hóa đơn đã cấp mã cơ quan thuế không được phép tự ý sửa trực tiếp; mọi sai sót phải xử lý qua thông báo 04/SS-HĐĐT hoặc hóa đơn điều chỉnh/thay thế."
  ],
  "pitfalls": [
    "Tính tổng tiền từ giá đã bao gồm VAT rồi chia ngược lại dẫn đến sai số làm tròn 1-2 VND khiến API nhà cung cấp từ chối.",
    "Không truyền refID chống trùng nên khi mạng timeout và worker retry làm phát sinh 2 hóa đơn thật cho cùng 1 đơn hàng.",
    "Dùng nhầm ký hiệu mẫu số hóa đơn năm cũ (ví dụ năm 2025) khi đã bước sang năm tài chính mới (2026)."
  ],
  "checklist": [
    "EInvoiceService hỗ trợ tối thiểu 1 nhà cung cấp chính (SInvoice / meInvoice / VNPT) với giao diện chuẩn hóa.",
    "Hàm kiểm tra làm tròn thuế GTGT và validate MST trước khi gọi API.",
    "Hàng đợi bất đồng bộ phát hành hóa đơn có retry và lưu trữ file PDF/XML.",
    "Quy trình xử lý hóa đơn điều chỉnh/thay thế khi phát sinh hoàn trả đơn hàng."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
