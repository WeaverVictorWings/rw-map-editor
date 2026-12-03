import fs from 'fs';
const K='/home/claude/rw-map-editor/kit/';
const {parseTmx,passability,unitsOf,terrainClasses,LAND,BUILD}=await import(K+'tmx.js');
const M=parseTmx(fs.readFileSync(process.argv[2],'utf8'));const W=M.width,H=M.height,P=passability(M);
const cities=JSON.parse(fs.readFileSync('/home/claude/wg/out/asia_cities.json','utf8'));
const U=unitsOf(M).map(o=>({c:Math.floor((o.x+10)/20),r:Math.floor((o.y+10)/20),t:+o.props.team,u:o.props.unit}));
const TC=terrainClasses(M).data;const plain=(c,r,rad)=>{for(let dy=-rad;dy<=rad;dy++)for(let dx=-rad;dx<=rad;dx++){const x=c+dx,y=r+dy;if(x<0||y<0||x>=W||y>=H||TC[y*W+x]!==0)return false;}return true;};
const occ=new Map();for(const u of U)occ.set(u.r*W+u.c,u);
const plan=JSON.parse(process.argv[3]);   // {team:{cx,cy,list:[[type,count]]}}
const out=[];const used=new Set();
const okCell=(c,r,flag)=>c>=0&&r>=0&&c<W&&r<H&&(P[r*W+c]&flag)===flag;
const free=(c,r,rad)=>{for(let dy=-rad;dy<=rad;dy++)for(let dx=-rad;dx<=rad;dx++){const x=c+dx,y=r+dy;if(occ.has(y*W+x)||used.has(y*W+x))return false;}return true;};
const foe=(c,r,t,rad)=>U.some(u=>u.t!==t&&u.t>=-1&&Math.abs(u.c-c)<=rad&&Math.abs(u.r-r)<=rad);
const area=(c,r,rad,flag)=>{for(let dy=-rad;dy<=rad;dy++)for(let dx=-rad;dx<=rad;dx++)if(!okCell(c+dx,r+dy,flag))return false;return true;};
const RAD={experimentalLandFactory:4,landFactory:3,mechFactory:3};
for(const [t,cfg] of Object.entries(plan)){
  const cands=[];for(let r=cfg.cy-45;r<=cfg.cy+45;r++)for(let c=cfg.cx-45;c<=cfg.cx+45;c++)cands.push([c,r,Math.hypot(c-cfg.cx,r-cfg.cy)]);
  cands.sort((a,b)=>a[2]-b[2]);
  for(const [type,n] of cfg.list){
    const rad=RAD[type]||0;let got=0;
    for(const [c,r,d] of cands){
      if(got>=n)break;if(d<(rad?6:3))continue;
      if(rad){if(!plain(c,r,rad+2)||!area(c,r,rad,LAND|BUILD)||!free(c,r,rad+1)||foe(c,r,+t,12))continue;}
      else{if(!plain(c,r,3)||!area(c,r,2,LAND)||!free(c,r,1)||foe(c,r,+t,10))continue;}
      // 工厂/单位之间错开
      for(let dy=-(rad||0);dy<=(rad||0);dy++)for(let dx=-(rad||0);dx<=(rad||0);dx++)used.add((r+dy)*W+c+dx);used.add(r*W+c);
      out.push({unit:type,team:+t,c,r,d:Math.round(d)});got++;
    }
    console.error('队',t,type,'要',n,'放',got);
  }
}
fs.writeFileSync(process.argv[4],JSON.stringify(out));
