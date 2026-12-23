(function(){
  var a = document.getElementById('audio');
  if(!a) return;
  var btn = document.getElementById('playBtn');
  var seek = document.getElementById('seek');
  var cur = document.getElementById('cur');
  var dur = document.getElementById('dur');
  var spd = document.getElementById('speed');
  var bars = document.getElementById('bars');
  var N = 30, els = [];
  for(var i=0;i<N;i++){ var b=document.createElement('i'); bars.appendChild(b); els.push(b); }
  var rates = [1, 1.25, 1.5], ri = 0;

  function fmt(s){
    if(!isFinite(s) || s < 0) return '--:--';
    var m = Math.floor(s/60), x = Math.floor(s%60);
    return m + ':' + (x<10?'0':'') + x;
  }
  function paint(){
    var d = a.duration || 0;
    var p = d ? (a.currentTime / d) : 0;
    seek.value = (p*100).toFixed(2);
    cur.textContent = fmt(a.currentTime);
    dur.textContent = d ? fmt(Math.round(d)) : '--:--';
    var on = Math.round(p*N);
    for(var i=0;i<N;i++) els[i].className = (i<on?'on':'');
  }
  a.addEventListener('loadedmetadata', paint);
  a.addEventListener('timeupdate', paint);
  a.addEventListener('ended', function(){ btn.textContent='▶'; paint(); });

  btn.addEventListener('click', function(){
    if(a.paused){ a.play(); btn.textContent='❚❚'; }
    else { a.pause(); btn.textContent='▶'; }
  });
  seek.addEventListener('input', function(){
    if(a.duration) a.currentTime = (seek.value/100) * a.duration;
    paint();
  });
  spd.addEventListener('click', function(){
    ri = (ri+1) % rates.length;
    a.playbackRate = rates[ri];
    spd.textContent = rates[ri] + '×';
  });
  a.addEventListener('error', function(){
    var sec = a.closest('.player');
    btn.disabled = true; btn.style.opacity = '.45'; btn.textContent='▶';
    if(sec && !sec.querySelector('.player-note')){
      var n = document.createElement('div');
      n.className = 'player-note';
      n.textContent = 'الصوت لسه بيتجهز — الشرح المكتوب تحت كامل وتقدر تذاكر منه.';
      sec.appendChild(n);
    }
  });
  paint();
})();
