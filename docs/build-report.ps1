# Build the deliverable PDF from PROJECT-REPORT.md.
# Requires Pandoc (with xelatex) on PATH.
param(
    [string]$Output = (Join-Path (Split-Path -Parent $PSScriptRoot) 'PFEL-Project-Report.pdf')
)

$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    pandoc 'PROJECT-REPORT.md' `
        --to pdf `
        --pdf-engine=xelatex `
        --toc `
        --toc-depth=1 `
        --number-sections `
        --syntax-highlighting=tango `
        -V documentclass=article `
        -V papersize=a4 `
        -V geometry:margin=2.2cm `
        -V fontsize=11pt `
        -V mainfont="Segoe UI" `
        -V monofont="Consolas" `
        -V colorlinks=true `
        -H 'docs/report-header.tex' `
        --pdf-engine-opt=-interaction=nonstopmode `
        -o $Output

    if ($LASTEXITCODE -ne 0) {
        throw "pandoc failed with exit code $LASTEXITCODE"
    }
    Write-Host "PDF written to $Output"
}
finally {
    Pop-Location
}
