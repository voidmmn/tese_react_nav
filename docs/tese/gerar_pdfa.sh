#!/bin/bash
# Gera a versao PDF/A-2b da tese para o Repositorio Institucional da UFU.
# Uso: ./gerar_pdfa.sh   (compila antes com ./compilar.sh)
set -e
cd "$(dirname "$0")"
ICC=/usr/share/color/icc/ghostscript/
gs -q --permit-file-read=$ICC -dPDFA=2 -dBATCH -dNOPAUSE -dNOOUTERSAVE \
   -dPDFACompatibilityPolicy=1 -sColorConversionStrategy=RGB -sDEVICE=pdfwrite \
   -sOutputFile=Tese_Milton_Miranda_Neto_PDFA.pdf deposito/PDFA_def.ps Tese_Milton_Miranda_Neto.pdf
echo "OK  $(pdfinfo Tese_Milton_Miranda_Neto_PDFA.pdf | awk '/^Pages/{print $2}') paginas"
