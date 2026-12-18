import os,sys
from app import init,db,uid,pw
init()
password=os.getenv('DEMO_PASSWORD')
if not password or len(password)<8:sys.exit('Set DEMO_PASSWORD to a temporary password of at least 8 characters.')
with db() as c:
 for prefix,name,clients in [('a','Harbor Accounting',['Juniper Transit','Meridian Venue Works','OCR and Recovery']),('b','Summit Accounting',['Cedar Fulfilment'])]:
  email=f'owner-{prefix}@demo.example'
  if c.execute('SELECT 1 FROM users WHERE email=?',(email,)).fetchone():continue
  f=uid();c.execute('INSERT INTO firms VALUES(?,?)',(f,name));c.execute('INSERT INTO users VALUES(?,?,?,?,?)',(uid(),email,pw(password),f,'owner'))
  ids=[]
  for name in clients:
   i=uid();ids.append(i);c.execute('INSERT INTO clients(id,firm,name) VALUES(?,?,?)',(i,f,name))
  for role in ('accountant','client'):
   u=uid();c.execute('INSERT INTO users VALUES(?,?,?,?,?)',(u,f'{role}-{prefix}@demo.example',pw(password),f,role));c.execute('INSERT INTO assignments VALUES(?,?)',(u,ids[0]))
print('Demo accounts created; upload fixtures manually to matching workspaces.')
