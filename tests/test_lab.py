import io, wave
import numpy as np
from fastapi.testclient import TestClient
import app
from speaker import rank, read_wav, speech_blocks, VoiceError

client=TestClient(app.app)
def setup_function(): client.post('/api/reset')
def test_wake():
    assert app.should_reply('Hey, Dungeon Master, look here','addressed')
    assert app.should_reply('DM, help','addressed')
    assert not app.should_reply('Maybe the DM can help','addressed')
    assert app.should_reply('hello','manual')
    assert app.should_reply('hello','automatic')
def test_rank():
    p={'a':[1,0],'b':[0,1]}
    assert rank([1,0],p)['player_id']=='a'
    assert rank([1,1],p)['player_id'] is None
    assert rank([1,0],{})['player_id'] is None
def test_wav():
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(np.zeros(8000,dtype='<i2').tobytes())
    a=read_wav(b.getvalue());assert len(a)==16000;assert len(speech_blocks(a))==0
def test_players_and_reset():
    for i in range(6): assert client.post('/api/players',json={'name':f'p{i}','character':f'c{i}'}).status_code==200
    assert client.post('/api/players',json={'name':'seven','character':'seven'}).status_code==400
    key=client.get('/api/state').json()['players'][0]['id']
    assert client.post('/api/enroll',data={'player_id':key},files={'audio':('a.wav',b'abc','audio/wav')}).status_code==400
    assert client.post('/api/reset').json()['players']==[]
def test_addressed_does_not_call_model(monkeypatch):
    def bad(*a): raise AssertionError('unexpected model call')
    monkeypatch.setattr(app,'dm_reply',bad)
    r=client.post('/api/turn',json={'text':'maybe we go left','mode':'addressed'});assert r.status_code==200;assert r.json()['reply'] is None
def test_mocked_turn(monkeypatch):
    monkeypatch.setattr(app,'dm_reply',lambda *a:'Roll a d20.');monkeypatch.setattr(app,'voice',lambda *a:'YWJj')
    r=client.post('/api/turn',json={'text':'DM, I inspect the well','mode':'addressed'});assert r.status_code==200;assert r.json()['reply']=='Roll a d20.'
    assert r.json()['audio']=='YWJj'
def test_index(): assert client.get('/').status_code==200
