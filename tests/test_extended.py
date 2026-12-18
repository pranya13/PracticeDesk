import threading
from test_system import fixture
from app import app,db,init,process_one
from fastapi.testclient import TestClient
from extraction import extract

def test_concurrent_and_restart(monkeypatch):
 import app as mod
 init(); a=TestClient(app); b=TestClient(app)
 for c,e in [(a,'parallel-a'),(b,'parallel-b')]:
  assert c.post('/api/signup',json={'email':e+'@test.example','password':'password123','firm':e}).status_code==200
 j=a.post('/api/clients',json={'name':'A'}).json()['id']; k=b.post('/api/clients',json={'name':'B'}).json()['id']
 f=fixture('01_text_invoice.pdf')
 def up(c,w):return c.post(f'/api/c/{w}/upload',files={'files':(f.name,f.read_bytes())}).json()[0]['id']
 x=up(a,j); assert process_one(); y=up(b,k)
 entered=threading.Event(); release=threading.Event(); original=mod.extract
 def slow(*args):entered.set();assert release.wait(10);return original(*args)
 monkeypatch.setattr(mod,'extract',slow)
 t=threading.Thread(target=process_one);t.start()
 try:
  assert entered.wait(5)
  assert b.get(f'/api/c/{k}/documents').json()[0]['status']=='Processing'
  assert a.post(f'/api/c/{j}/chat',json={'question':'invoice total'}).json()['ready_documents']==1
  assert b.post(f'/api/c/{k}/chat',json={'question':'invoice total'}).json()['ready_documents']==0
  for suffix in ['original','extraction']:
   assert b.get(f'/api/c/{j}/d/{x}/{suffix}').status_code==403
  assert b.get(f'/api/c/{j}/history').status_code==403
  assert b.post(f'/api/c/{j}/chat',json={'question':'invoice total'}).status_code==403
 finally:release.set();t.join(15)
 assert b.get(f'/api/c/{k}/documents').json()[0]['status']=='Ready'
 monkeypatch.setattr(mod,'extract',original)
 with db() as c:c.execute('UPDATE documents SET status="Processing",attempts=1 WHERE id=?',(y,))
 with TestClient(app):
  import time
  for _ in range(100):
   with db() as c: status=c.execute('SELECT status FROM documents WHERE id=?',(y,)).fetchone()[0]
   if status=='Ready':break
   time.sleep(.1)
  assert status=='Ready'

def test_rotated_and_ocr_regions():
 f=fixture('*rotated.jpg');x=extract(f.read_bytes(),f.name,'rotated')
 assert x['fields']['vendor']['value'] and x['fields']['invoice_number']['value']
 assert any('bbox' in w['source'] for w in x['warnings'])
