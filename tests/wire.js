// End to end, isolated loopback only. No contact with the board or the user's threads.
const fs=require('fs'), udp=require('dgram'),cp=require('child_process'),assert=require('assert');
const sock=udp.createSocket('udp4');
const app=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync('build/ui.wasm'))).exports;
let received=0;
const timeout=setTimeout(()=>{sock.close();throw new Error('bridge timeout')},6500);
sock.on('message',packet=>{
    assert.equal(packet.length,42);
    new Uint8Array(app.memory.buffer,app.frame(),42).set(packet);
    assert.equal(app.receive(received++*1000),received===1?1:2);
    app.draw(received*1000,20261226,6,11,31);
    if(received===2){
        assert(app.alerting());app.press(130,602,2020);assert(!app.alerting());
        assert.equal(app.receive(2500),0);
        assert.equal(app.expire(11000),1);
        clearTimeout(timeout);sock.close();console.log('OK: Python → UDP → WASM → acknowledge');
    }
});
sock.bind(0,'127.0.0.1',()=>{
    cp.execFileSync('python3',['-c',`
import socket
from bridge.t3_pebble import Summary
s=Summary()
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as out:
    for pending in (set(),{('b','x')}):
        out.sendto(s.update({'a','b'},pending)[0],('127.0.0.1',${sock.address().port}))
`]);
});
