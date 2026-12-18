"""Optional idempotent fixture import after seed.py; worker processes queued files."""
from app import db,uid,init
from pathlib import Path
import hashlib,time
init()
root=Path(__file__).parent/'fixtures'/'UBI_SDE_Dense_Demo_Fixtures'
with db() as c:
 for folder,name in [('01_Juniper_Transit','Juniper Transit'),('02_Meridian_Venue_Works','Meridian Venue Works'),('03_Cedar_Fulfilment','Cedar Fulfilment'),('04_OCR_And_Recovery','OCR and Recovery')]:
  row=c.execute('SELECT cl.id FROM clients cl JOIN firms f ON f.id=cl.firm JOIN users u ON u.firm=f.id WHERE cl.name=? AND u.email=?',(name,'owner-b@demo.example' if folder.startswith('03') else 'owner-a@demo.example')).fetchone()
  if not row:raise SystemExit('Run seed.py first')
  for p in (root/folder).iterdir():
   if p.suffix.lower() not in ('.pdf','.png','.jpg','.jpeg'):continue
   data=p.read_bytes();c.execute('INSERT OR IGNORE INTO documents(id,client,name,hash,bytes,status,stage,created) VALUES(?,?,?,?,?,"Queued","waiting",?)',(uid(),row[0],p.name,hashlib.sha256(data).hexdigest(),data,time.time()))
print('Fixtures queued; start application to process them. Corrupted sample is expected to fail.')
