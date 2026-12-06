# Construit le PDF du rapport à partir de RAPPORT-PROJET.md.
# Nécessite Pandoc (avec XeLaTeX) dans le PATH.
param(
    [string]$Output = (Join-Path (Split-Path -Parent $PSScriptRoot) 'Rapport-Projet-PFEL.pdf')
)

$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    pandoc 'RAPPORT-PROJET.md' `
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
        throw "pandoc a échoué avec le code $LASTEXITCODE"
    }
    Write-Host "PDF écrit dans $Output"
}
finally {
    Pop-Location
}
