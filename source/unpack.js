// rebuilds the avatar from its compact file
export function unpack(H,u8){let q=0,size=0;for(const o of H){for(const[k,b]of[['p',2],['nn',1],['c',1],...(o.d?[['d',2]]:[]),['i',0]]){size=(size+3)&~3;o['_'+k]=size;size+=k==='i'?o.t*3*(o.big?4:2):o.v*3*b}}
 const buf=new ArrayBuffer(size);const col=(A,n,w)=>{for(let k=0;k<3;k++){let s=0;for(let i=0;i<n;i++){let z=u8[q+i];if(w===2)z|=u8[q+n+i]<<8;s+=(z>>>1)^-(z&1);A[i*3+k]=s}q+=n*w}};
 for(const o of H){col(new Uint16Array(buf,o._p,o.v*3),o.v,2);col(new Int8Array(buf,o._nn,o.v*3),o.v,1);col(new Uint8Array(buf,o._c,o.v*3),o.v,1);if(o.d){col(new Int16Array(buf,o._d,o.v*3),o.v,2);o.d=o._d}
  const n=o.t*3,I=new(o.big?Uint32Array:Uint16Array)(buf,o._i,n);let hw=0;for(let i=0;i<n;i++){const v=hw-(u8[q+i]|u8[q+n+i]<<8|u8[q+2*n+i]<<16);I[i]=v;if(v===hw)hw++}q+=n*3;o.p=o._p;o.nn=o._nn;o.c=o._c;o.i=o._i}return buf}
