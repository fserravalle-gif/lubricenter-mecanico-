from pathlib import Path
import runpy,sys
root=Path(sys.argv[1])
sys.argv=[sys.argv[0],str(root)]
runpy.run_path('android-patches/1.8.8.41/apply-recovery-stock-patch.py',run_name='__main__')
app=root/'app/src/main/assets/www/app.js'
s=app.read_text()
old="await saveLocal();localStorage.setItem('lubricenter.mechanic.last-import'"
new="await saveLocal();await createAutomaticBackup(next,true);localStorage.setItem('lubricenter.mechanic.last-import'"
if old not in s: raise SystemExit('Post-import automatic backup anchor missing')
app.write_text(s.replace(old,new,1))
print('Added immediate snapshot after successful backup import.')
