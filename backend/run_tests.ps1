Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "       HIREX BACKEND TESTS" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

python manage.py test --verbosity 2

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "ALL BACKEND TESTS PASSED!" -ForegroundColor Green
}
else {
    Write-Host ""
    Write-Host "TESTS FAILED. CHECK THE ERRORS ABOVE." -ForegroundColor Red
    exit 1
}