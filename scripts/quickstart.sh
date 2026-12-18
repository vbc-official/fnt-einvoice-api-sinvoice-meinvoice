#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="407"
SKILL_SLUG="fnt-einvoice-api-sinvoice-meinvoice"
REPO_URL="https://github.com/vbc-official/fnt-einvoice-api-sinvoice-meinvoice.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Tài khoản API nhà cung cấp HĐĐT" "Nhà cung cấp (MISA meInvoice, Viettel SInvoice, VNPT), AppId/Username, Password/Secret, MST đơn vị bán và ký hiệu mẫu hóa đơn (ví dụ 1C26TAA)."
  printf '  - %s: %s\n' "Thông tin chữ ký số (HSM / USB Token)" "Cấu hình ký số tập trung qua HSM hoặc Cloud CA để hệ thống tự động ký phát hành 24/7 không cần cắm USB Token."
  printf '  - %s: %s\n' "Thông tin người mua hàng" "Tên đơn vị/người mua, Mã số thuế (nếu xuất công ty), địa chỉ, email nhận hóa đơn hoặc CCCD/định danh theo quy định mới."
  printf '  - %s: %s\n' "Chi tiết hàng hóa & thuế suất" "Danh sách dòng hàng (tên, ĐVT, số lượng, đơn giá trước thuế), mức thuế suất GTGT (0%, 5%, 8%, 10%, KCT) và tổng tiền thanh toán."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] EInvoiceService hỗ trợ tối thiểu 1 nhà cung cấp chính (SInvoice / meInvoice / VNPT) với giao diện chuẩn hóa."
  printf '%s\n' "2. [ ] Hàm kiểm tra làm tròn thuế GTGT và validate MST trước khi gọi API."
  printf '%s\n' "3. [ ] Hàng đợi bất đồng bộ phát hành hóa đơn có retry và lưu trữ file PDF/XML."
  printf '%s\n' "4. [ ] Quy trình xử lý hóa đơn điều chỉnh/thay thế khi phát sinh hoàn trả đơn hàng."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
