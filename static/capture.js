class CaptureProcessor extends AudioWorkletProcessor {
  constructor(){super();this.buffer=new Float32Array(2048);this.offset=0;}
  process(inputs){const a=inputs[0]?.[0];if(a){for(let i=0;i<a.length;i++){this.buffer[this.offset++]=a[i];if(this.offset===this.buffer.length){this.port.postMessage(this.buffer,[this.buffer.buffer]);this.buffer=new Float32Array(2048);this.offset=0;}}}return true;}
}
registerProcessor('storykeeper-capture',CaptureProcessor);
