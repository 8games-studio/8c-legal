// 開いた端末で行き先を替える。移れない時は、その端末のストアのボタンだけを残す。
// iPad の Safari は Mac と名乗るので、触れる画面かどうかも見る。
const ua = navigator.userAgent;
const apple = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
const android = /Android/.test(ua);
const drop = id => { for (const i of [id, id + '-mark']) document.getElementById(i).hidden = true; };
if (GO.ios) document.getElementById('ios').href = GO.ios;
if (android) { drop('ios'); location.replace(GO.android); }
else if (apple) { drop('android'); if (GO.ios) location.replace(GO.ios); }
else if (GO.lp) location.replace(GO.lp);
