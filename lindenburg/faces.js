

window.FACES=(()=>{try{if(parent!==window&&parent.FACES)return parent.FACES;}catch(e){}
  const P={},J={},KEEP=[];
  const blob=s=>{const i=s.indexOf(','),b=atob(s.slice(i+1)),a=new Uint8Array(b.length);for(let q=0;q<b.length;q++)a[q]=b.charCodeAt(q);return URL.createObjectURL(new Blob([a],{type:'image/webp'}));};
  const get1=(ch,n)=>fetch('img/f/'+ch+'.json').then(r=>{if(!r.ok)throw 0;return r.json();}).catch(e=>{if(n<=0)throw e;return new Promise(r=>setTimeout(r,600)).then(()=>get1(ch,n-1));});
  const load=ch=>J[ch]||(J[ch]=get1(ch,2).then(d=>{const o={},w=[];for(const e in d){o[e]=blob(d[e]);const i=new Image();i.src=o[e];KEEP.push(i);w.push(i.decode?i.decode().catch(()=>{}):0);}
    P[ch]=o;return Promise.race([Promise.all(w),new Promise(r=>setTimeout(r,1500))]);}).catch(()=>{delete J[ch];}));
  return {load,all:l=>Promise.all([...new Set(l)].map(load)),has:ch=>!!P[ch],get:(ch,e)=>(P[ch]&&P[ch][e])||''};})();
