<#
.SYNOPSIS
PowerShell runner for standalone skill repository fnt-einvoice-api-sinvoice-meinvoice.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/fnt-einvoice-api-sinvoice-meinvoice'
)

$ErrorActionPreference = 'Stop'
$SkillId = '407'
$SkillSlug = 'fnt-einvoice-api-sinvoice-meinvoice'
$RepoUrl = 'https://github.com/vbc-official/fnt-einvoice-api-sinvoice-meinvoice.git'

$RequiredInputs = @(
    @{ Field = 'Tài khoản API nhà cung cấp HĐĐT'; Detail = 'Nhà cung cấp (MISA meInvoice, Viettel SInvoice, VNPT), AppId/Username, Password/Secret, MST đơn vị bán và ký hiệu mẫu hóa đơn (ví dụ 1C26TAA).' },
    @{ Field = 'Thông tin chữ ký số (HSM / USB Token)'; Detail = 'Cấu hình ký số tập trung qua HSM hoặc Cloud CA để hệ thống tự động ký phát hành 24/7 không cần cắm USB Token.' },
    @{ Field = 'Thông tin người mua hàng'; Detail = 'Tên đơn vị/người mua, Mã số thuế (nếu xuất công ty), địa chỉ, email nhận hóa đơn hoặc CCCD/định danh theo quy định mới.' },
    @{ Field = 'Chi tiết hàng hóa & thuế suất'; Detail = 'Danh sách dòng hàng (tên, ĐVT, số lượng, đơn giá trước thuế), mức thuế suất GTGT (0%, 5%, 8%, 10%, KCT) và tổng tiền thanh toán.' }
)
$Checklist = @(
    'EInvoiceService hỗ trợ tối thiểu 1 nhà cung cấp chính (SInvoice / meInvoice / VNPT) với giao diện chuẩn hóa.',
    'Hàm kiểm tra làm tròn thuế GTGT và validate MST trước khi gọi API.',
    'Hàng đợi bất đồng bộ phát hành hóa đơn có retry và lưu trữ file PDF/XML.',
    'Quy trình xử lý hóa đơn điều chỉnh/thay thế khi phát sinh hoàn trả đơn hàng.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tích hợp API xuất Hóa đơn điện tử tự động (SInvoice, meInvoice, VNPT)'
            Category = 'Tích hợp Web/App & Fintech Việt Nam'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
