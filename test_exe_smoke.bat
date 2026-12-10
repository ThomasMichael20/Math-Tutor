@echo off
REM Smoke-Test: startet die EXE headless (offscreen), wartet 25s, beendet sie.
REM Erfolg = kein sofortiger Absturz (Prozess laeuft noch nach 25s).
set QT_QPA_PLATFORM=offscreen
start /b /wait python -c "import subprocess,os,time; env=dict(os.environ); p=subprocess.Popen([r'dist\Mathe_Tutor.exe'], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); time.sleep(25); rc=p.poll(); print('SOFORT-ABSTURZ rc=', rc) if rc is not None else print('EXE LAEUFT nach 25s, stoppe'); p.terminate() if rc is None else None; p.wait(timeout=15); out=p.stdout.read(); print('OUTPUT:', out[:400] if out.strip() else '(leer)')"
echo SMOKE-TEST ENDE
pause
