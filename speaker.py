"""Optional, session-local voice embeddings. No enrollment audio is saved."""
import io, os, wave
import numpy as np

class VoiceError(ValueError): pass

def read_wav(data):
    try:
        with wave.open(io.BytesIO(data), 'rb') as w:
            rate, channels, width, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
            if width != 2 or channels != 1 or not 8000 <= rate <= 96000 or n/rate > 65:
                raise VoiceError('Expected mono 16-bit PCM WAV, up to 65 seconds.')
            raw = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32)/32768
    except (wave.Error, EOFError, ZeroDivisionError) as e:
        raise VoiceError('Invalid WAV audio') from e
    if not len(raw): raise VoiceError('Empty audio')
    if rate != 16000:
        raw = np.interp(np.arange(round(len(raw)*16000/rate))*rate/16000, np.arange(len(raw)), raw).astype(np.float32)
    return raw

def speech_blocks(samples):
    # Simple energy filtering; not true VAD or overlap detection.
    frames = [samples[i:i+320] for i in range(0,len(samples),320)]
    if not frames: return samples
    energy = np.array([np.sqrt(np.mean(f*f)) for f in frames])
    threshold = max(0.003, float(np.quantile(energy, .9))*.12)
    return np.concatenate([f for f,e in zip(frames,energy) if e >= threshold]) if np.any(energy>=threshold) else np.array([],dtype=np.float32)

def unit(v):
    v=np.asarray(v,dtype=np.float32).reshape(-1)
    return v/max(float(np.linalg.norm(v)),1e-8)

def rank(query, profiles, threshold=.45, margin=.10):
    scores=sorted(((k,float(np.dot(unit(query),unit(v)))) for k,v in profiles.items()),key=lambda x:x[1],reverse=True)
    if not scores: return {'player_id':None,'score':None,'margin':None,'reason':'No enrolled profiles'}
    k,score=scores[0]; gap=score-scores[1][1] if len(scores)>1 else None
    matched=score>=threshold and (gap is None or gap>=margin)
    return {'player_id':k if matched else None,'score':round(score,3),'margin':round(gap,3) if gap is not None else None,'reason':'Matched' if matched else 'Ambiguous or weak match'}

class SpeakerEngine:
    def __init__(self): self.model=None; self.profiles={}
    def load(self):
        if self.model is None:
            try:
                from speechbrain.inference.speaker import EncoderClassifier
            except ImportError as e:
                raise VoiceError('Speaker recognition is optional. Install requirements-speaker.txt and restart.') from e
            self.model=EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb',savedir='models/ecapa',run_opts={'device':'cpu'})
    def embed(self,samples):
        self.load()
        import torch
        with torch.inference_mode():
            return unit(self.model.encode_batch(torch.from_numpy(samples).unsqueeze(0)).cpu().numpy())
    def enroll(self,key,audio):
        samples=speech_blocks(read_wav(audio))
        if len(samples)<16000*8: raise VoiceError('Please provide at least 8 seconds of clear speech; aim for 20–30 seconds.')
        chunks=np.array_split(samples,max(2,len(samples)//64000))
        vectors=[self.embed(s) for s in chunks if len(s)>=16000*2]
        self.profiles[key]=unit(np.mean(vectors,axis=0))
        return round(len(samples)/16000,1)
    def identify(self,audio):
        if not self.profiles: return {'player_id':None,'score':None,'margin':None,'reason':'No enrolled profiles'}
        samples=speech_blocks(read_wav(audio))
        if len(samples)<16000*1.5: return {'player_id':None,'score':None,'margin':None,'reason':'Speech too short'}
        return rank(self.embed(samples),self.profiles,float(os.getenv('SPEAKER_THRESHOLD','.45')),float(os.getenv('SPEAKER_MARGIN','.10')))
