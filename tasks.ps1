# Equivalente de Makefile para Windows: .\tasks.ps1 dev|test|lint|format|screenshots|e2e|audit
param([Parameter(Mandatory = $true)][string]$Task)
$py = ".\.venv\Scripts\python.exe"
switch ($Task) {
    "dev"         { & $py manage.py migrate; if ($?) { & $py manage.py createcachetable }; if ($?) { & $py manage.py runserver } }
    "test"        { & $py -m pytest }
    "lint"        { & $py -m ruff check .; if ($?) { & $py -m ruff format --check . } }
    "format"      { & $py -m ruff format .; & $py -m ruff check --fix . }
    "screenshots" { & $py -m pytest -m e2e tests/e2e/test_screenshots.py -p no:cacheprovider }
    "e2e"         { & $py -m pytest -m e2e tests/e2e }
    "audit"       { & $py -m pip_audit -r requirements.txt -r requirements-dev.txt }
    default       { Write-Error "Tarea desconocida: $Task" ; exit 1 }
}
exit $LASTEXITCODE
