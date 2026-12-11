@echo off
rem Paivittaa pooltilastot: hakee datan, laskee tilastot, rakentaa index.html:n ja testaa sen.
rem Aja tuplaklikkaamalla tai komentorivilta. Julkaisu artifact-linkkiin: pyyda Claudea.
cd /d "%~dp0"
call npm run update
echo.
if errorlevel 1 (echo PAIVITYS EPAONNISTUI - katso virheet ylta.) else (
  echo Valmis. Jaettava tiedosto on kansiossa jaettavat\ - laheta uusin.
  echo Muutokset: git diff --stat data/
  start "" "%~dp0jaettavat"
)
pause
