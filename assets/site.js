/* RxLogix concept site — hand-written vanilla JS. No trackers, no external calls. */
(function(){
  "use strict";
  var $=function(s,c){return (c||document).querySelector(s)}, $$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Header menus (one open at a time, Escape restores focus) ---------- */
  var btns=$$(".navbtn");
  function closeAll(except){btns.forEach(function(b){if(b!==except){b.setAttribute("aria-expanded","false");var p=document.getElementById(b.getAttribute("aria-controls"));if(p)p.hidden=true;}});}
  btns.forEach(function(b){
    b.addEventListener("click",function(e){
      e.stopPropagation();
      var open=b.getAttribute("aria-expanded")==="true";
      closeAll(b);
      b.setAttribute("aria-expanded",String(!open));
      document.getElementById(b.getAttribute("aria-controls")).hidden=open;
    });
  });
  document.addEventListener("click",function(e){ if(!e.target.closest(".panel")) closeAll(); });
  document.addEventListener("keydown",function(e){
    if(e.key!=="Escape")return;
    var openBtn=btns.filter(function(b){return b.getAttribute("aria-expanded")==="true"})[0];
    if(openBtn){closeAll();openBtn.focus();}
    var mt=$(".menu-toggle"); if(mt && mt.getAttribute("aria-expanded")==="true"){toggleMobile(false);mt.focus();}
  });
  /* Mobile menu */
  var mt=$(".menu-toggle"), mnav=$("#mnav");
  function toggleMobile(open){ if(!mt)return; mt.setAttribute("aria-expanded",String(open)); mnav.hidden=!open; mt.querySelector(".lbl").textContent=open?mt.dataset.close:mt.dataset.open; document.body.style.overflow=open?"hidden":""; }
  if(mt) mt.addEventListener("click",function(){toggleMobile(mt.getAttribute("aria-expanded")!=="true");});

  /* ---------- Film player (code-drawn, silent, captions + transcript) ---------- */
  function Player(root, film){
    var stage=$(".stage",root), cap=$(".caption",root), poster=$(".poster",root), play=$(".pp",root), bar=$("input[type=range]",root), t=$(".t",root), ccb=$(".ccb",root);
    var tr=root.parentNode.querySelector(".transcript ol");
    stage.innerHTML=film.scenes.map(function(s){return '<div class="scene" aria-hidden="true">'+s[1]+'</div>'}).join("");
    if(tr) tr.innerHTML=film.scenes.map(function(s){return "<li>"+fmt(s[0])+" — "+s[2]+"</li>"}).join("");
    var scenes=$$(".scene",stage), pos=0, playing=false, last=0, raf=0, cc=true, cur=-1;
    bar.max=film.length; bar.step=0.1;
    function fmt(s){s=Math.floor(s);return Math.floor(s/60)+":"+("0"+s%60).slice(-2)}
    function render(){
      var idx=0; film.scenes.forEach(function(s,i){ if(pos>=s[0]) idx=i; });
      if(idx!==cur){ scenes.forEach(function(el,i){el.classList.toggle("on",i===idx)}); cur=idx;
        if(tr) $$("li",tr).forEach(function(li,i){li.classList.toggle("cur",i===idx)}); }
      cap.textContent=cc?film.scenes[idx][2]:"";
      bar.value=pos; bar.setAttribute("aria-valuetext",fmt(pos)+" of "+fmt(film.length));
      t.textContent=fmt(pos)+" / "+fmt(film.length);
    }
    function tick(ts){ if(!playing)return; if(last) pos+=(ts-last)/1000; last=ts;
      if(pos>=film.length){pos=film.length;setPlaying(false);} render(); if(playing) raf=requestAnimationFrame(tick); }
    function setPlaying(p){ playing=p; last=0; poster.hidden=true;
      play.innerHTML=p?root.dataset.pause:root.dataset.play; play.setAttribute("aria-label",p?"Pause":"Play");
      if(p){ if(pos>=film.length)pos=0; raf=requestAnimationFrame(tick);} else cancelAnimationFrame(raf);
      document.dispatchEvent(new CustomEvent(p?"film_start":"film_pause"));
    }
    $(".bigplay",root).addEventListener("click",function(){setPlaying(true);play.focus();});
    play.addEventListener("click",function(){setPlaying(!playing)});
    bar.addEventListener("input",function(){pos=parseFloat(bar.value);poster.hidden=true;render();});
    ccb.addEventListener("click",function(){cc=!cc;ccb.setAttribute("aria-pressed",String(cc));render();});
    root.addEventListener("keydown",function(e){ if(e.key===" "&&e.target===root){e.preventDefault();setPlaying(!playing);} });
    render();
    return {stop:function(){setPlaying(false)}, load:function(f){film=f;pos=0;cur=-1;playing=false;cancelAnimationFrame(raf);
      stage.innerHTML=f.scenes.map(function(s){return '<div class="scene" aria-hidden="true">'+s[1]+'</div>'}).join(""); scenes=$$(".scene",stage);
      if(tr) tr.innerHTML=f.scenes.map(function(s){return "<li>"+fmt(s[0])+" — "+s[2]+"</li>"}).join("");
      bar.max=f.length; poster.hidden=false; $(".poster h3",root).textContent=f.title; play.innerHTML=root.dataset.play; render();}};
  }
  var FILMS=window.RX_FILMS||{};
  var players={};
  $$(".player[data-film]").forEach(function(p){ players[p.id]=Player(p, FILMS[p.dataset.film]); });
  /* Film dialog */
  var dlg=$("#filmDialog"), opener=null;
  $$("[data-open-film]").forEach(function(b){
    b.addEventListener("click",function(){
      if(!dlg)return; opener=b; var key=b.dataset.openFilm;
      $("#filmTitle").textContent=FILMS[key].title;
      players.dlgPlayer.load(FILMS[key]);
      if(dlg.showModal) dlg.showModal(); else dlg.setAttribute("open","");
      $(".bigplay",dlg).focus();
    });
  });
  function closeDlg(){ if(!dlg)return; players.dlgPlayer.stop(); dlg.close(); if(opener) opener.focus(); }
  if(dlg){ $(".closebtn",dlg).addEventListener("click",closeDlg);
    dlg.addEventListener("cancel",function(e){e.preventDefault();closeDlg();});
    dlg.addEventListener("click",function(e){ if(e.target===dlg) closeDlg(); }); }

  /* ---------- Generic filter lists (Platform explorer, Solutions directory) ---------- */
  $$("[data-filter-list]").forEach(function(wrap){
    var list=$(wrap.dataset.filterList), items=$$("[data-tags]",list), count=$(".count",wrap.parentNode)||$(".count",list.parentNode), chips=$$(".chip",wrap);
    var unit=wrap.dataset.unit||"items";
    function apply(v){
      var n=0; items.forEach(function(it){ var show=v==="all"||it.dataset.tags.split(" ").indexOf(v)>-1; it.hidden=!show; if(show)n++; });
      chips.forEach(function(c){c.setAttribute("aria-pressed",String(c.dataset.v===v))});
      if(count) count.textContent="Showing "+n+" "+unit;
      var url=new URL(location.href); if(v==="all") url.searchParams.delete("f"); else url.searchParams.set("f",v); history.replaceState(null,"",url);
    }
    chips.forEach(function(c){c.addEventListener("click",function(){apply(c.dataset.v)})});
    apply(new URL(location.href).searchParams.get("f")||"all");
  });

  /* ---------- Architecture: select a product to reveal its modules ---------- */
  $$(".arch-pick").forEach(function(b){
    b.addEventListener("click",function(){
      var g=b.dataset.g, on=b.getAttribute("aria-pressed")!=="true";
      $$(".arch-pick").forEach(function(x){x.setAttribute("aria-pressed","false")});
      $$(".arch-col").forEach(function(c){ c.classList.remove("dim","on"); if(on){ if(c.dataset.g===g)c.classList.add("on"); else c.classList.add("dim"); } });
      b.setAttribute("aria-pressed",String(on));
      var live=$("#archLive"); if(live) live.textContent=on?(b.textContent+" selected: "+$$('.arch-col[data-g="'+g+'"] a').map(function(a){return a.textContent}).join(", ")):"All products shown";
    });
  });

  /* ---------- Interact: format + product + domain filters persisted in the URL ---------- */
  var ilist=$("#resList");
  if(ilist){
    var items=$$(".res",ilist), fchips=$$("#fmtChips .chip"), ps=$("#fProduct"), ds=$("#fDomain"), cnt=$("#resCount"), empty=$("#resEmpty");
    var st={f:"all",p:"",d:""};
    function readURL(){var u=new URL(location.href);st.f=u.searchParams.get("format")||"all";st.p=u.searchParams.get("product")||"";st.d=u.searchParams.get("domain")||"";}
    function apply(push){
      var n=0; items.forEach(function(it){ var ok=(st.f==="all"||it.dataset.fmt===st.f)&&(!st.p||it.dataset.product===st.p)&&(!st.d||it.dataset.domain===st.d); it.hidden=!ok; if(ok)n++; });
      fchips.forEach(function(c){c.setAttribute("aria-pressed",String(c.dataset.v===st.f))}); ps.value=st.p; ds.value=st.d;
      cnt.textContent=n+(n===1?" result":" results"); empty.hidden=n>0;
      var u=new URL(location.href); ["format","product","domain"].forEach(function(k){u.searchParams.delete(k)});
      if(st.f!=="all")u.searchParams.set("format",st.f); if(st.p)u.searchParams.set("product",st.p); if(st.d)u.searchParams.set("domain",st.d);
      history[push?"pushState":"replaceState"](null,"",u);
    }
    fchips.forEach(function(c){c.addEventListener("click",function(){st.f=c.dataset.v;apply(true)})});
    ps.addEventListener("change",function(){st.p=ps.value;apply(true)}); ds.addEventListener("change",function(){st.d=ds.value;apply(true)});
    $$(".reset").forEach(function(r){r.addEventListener("click",function(){st={f:"all",p:"",d:""};apply(true)})});
    window.addEventListener("popstate",function(){readURL();apply(false)});
    readURL(); apply(false);
  }

  /* ---------- PVOne.AI agent directory ---------- */
  var agents=$("#agentList");
  if(agents){
    var ach=$$("#agentChips .chip"), cards=$$(".agent",agents);
    function af(v){cards.forEach(function(c){c.hidden=!(v==="all"||c.dataset.w===v)}); ach.forEach(function(c){c.setAttribute("aria-pressed",String(c.dataset.v===v))});}
    ach.forEach(function(c){c.addEventListener("click",function(){af(c.dataset.v)})}); af("all");
  }

  /* ---------- Request a Demo form ---------- */
  var form=$("#demoForm");
  if(form){
    var T=JSON.parse($("#formText").textContent), q=new URL(location.href).searchParams;
    if(q.get("product") && form.product.querySelector('option[value="'+q.get("product")+'"]')) form.product.value=q.get("product");
    if(q.get("domain") && form.domain.querySelector('option[value="'+q.get("domain")+'"]')) form.domain.value=q.get("domain");
    form.source.value=q.get("from")||document.referrer.replace(location.origin,"")||"direct";
    var busy=false, summary=$("#errSummary");
    function setErr(el,msg){var e=document.getElementById(el.id+"-err"); e.textContent=msg?("⚠ "+msg):""; el.setAttribute("aria-invalid",msg?"true":"false");}
    function validate(){
      var errs=[];
      [["name",T.name],["email",T.email],["org",T.org],["country",T.country],["product",T.product]].forEach(function(p){
        var el=form[p[0]], v=(el.value||"").trim(), m="";
        if(!v) m=p[1];
        else if(p[0]==="email" && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) m=T.emailBad;
        else if(p[0]==="email" && /@(gmail|yahoo|hotmail|outlook)\./i.test(v)) m=T.emailWork;
        setErr(el,m); if(m) errs.push(el);
      });
      return errs;
    }
    form.addEventListener("submit",function(e){
      e.preventDefault(); if(busy) return;
      var errs=validate();
      if(errs.length){ summary.hidden=false; summary.textContent=T.summary.replace("{n}",errs.length); errs[0].focus(); return; }
      summary.hidden=true; busy=true; var sb=$("button[type=submit]",form); sb.disabled=true; sb.textContent=T.sending;
      var payload={name:form.name.value.trim(),email:form.email.value.trim().toLowerCase(),org:form.org.value.trim(),country:form.country.value,product:form.product.value,domain:form.domain.value,consent:form.consent.checked,source:form.source.value,ts:new Date().toISOString()};
      setTimeout(function(){
        if(q.get("simulate")==="fail"){ busy=false; sb.disabled=false; sb.textContent=T.retry; summary.hidden=false; summary.textContent=T.failed; summary.focus(); return; }
        // Store before showing success; de-duplicate by email + product (one request, one reference)
        var key="rx_demo_"+payload.email+"_"+payload.product, ref;
        try{ ref=localStorage.getItem(key); }catch(_){}
        if(!ref){ var d=new Date(); ref="RXL-"+d.toISOString().slice(0,10).replace(/-/g,"")+"-"+Math.random().toString(36).slice(2,6).toUpperCase();
          try{ localStorage.setItem(key,ref); localStorage.setItem("rx_last_ref",ref);}catch(_){}} 
        form.hidden=true; var s=$("#demoSuccess"); s.hidden=false; $("#refNo").textContent=ref;
        var pName=form.product.options[form.product.selectedIndex].text; $("#refProduct").textContent=pName;
        s.focus(); window.scrollTo({top:0,behavior:reduce?"auto":"smooth"});
      }, 650);
    });
    function recheck(el){ if(el.getAttribute("aria-invalid")!=="true") return; var errs=validate(); var fresh=errs.indexOf(el)<0;
      errs.forEach(function(x){ if(x!==el && !x.dataset.touched) {} }); if(!errs.length) summary.hidden=true; else summary.textContent=T.summary.replace("{n}",errs.length); }
    $$("input,select",form).forEach(function(el){ el.addEventListener("input",function(){recheck(el)}); el.addEventListener("change",function(){recheck(el)}); });
  }

  /* ---------- Site search with abbreviations + spelling suggestion ---------- */
  var sform=$("#searchForm");
  if(sform){
    var IDX=JSON.parse($("#searchIndex").textContent), qi=$("#q"), out=$("#searchOut");
    function lev(a,b){var m=[],i,j;for(i=0;i<=b.length;i++)m[i]=[i];for(j=0;j<=a.length;j++)m[0][j]=j;for(i=1;i<=b.length;i++)for(j=1;j<=a.length;j++)m[i][j]=b[i-1]===a[j-1]?m[i-1][j-1]:Math.min(m[i-1][j-1]+1,m[i][j-1]+1,m[i-1][j]+1);return m[b.length][a.length];}
    var STOP=["pv","the","a","an","and","of","for","to","in","rxlogix"];
    function run(q){
      q=(q||"").trim(); var ql=q.toLowerCase(); if(!q){out.innerHTML="";return;}
      var toks=ql.split(/[^a-z0-9.\u3040-\u9fff]+/).filter(function(w){return w.length>1 && STOP.indexOf(w)<0;});
      var scored=IDX.map(function(p){var s=0,t=p.t.toLowerCase(),k=(p.k||"").toLowerCase(),kw=k.split(" "),d=(p.d||"").toLowerCase();
        if(t===ql)s+=20; if(kw.indexOf(ql)>-1)s+=12; if(ql.length>2 && t.indexOf(ql)>-1)s+=8;
        toks.forEach(function(w){ if(t.indexOf(w)>-1)s+=4; if(kw.indexOf(w)>-1)s+=3; else if(k.indexOf(w)>-1)s+=1; if(d.indexOf(w)>-1)s+=1; });
        return {p:p,s:s};}).filter(function(x){return x.s>=3}).sort(function(a,b){return b.s-a.s}).slice(0,8);
      var best=null,bd=99; IDX.forEach(function(p){var dd=lev(ql,p.t.toLowerCase()); if(dd<bd){bd=dd;best=p;}});
      var html="";
      if(best && bd>0 && bd<=3 && (!scored.length || scored[0].p!==best)) html+='<p class="lead">Did you mean <a href="'+best.u+'"><strong>'+best.t+'</strong></a>?</p>';
      if(!scored.length){
        if(!(best && bd<=3)) html+='<p class="lead">No matches for “'+q.replace(/</g,"&lt;")+'”. Try a category or <a href="'+sform.dataset.contact+'">contact us</a>.</p>';
        html+='<div class="filters">'+["Platform","Solutions","PVOne.AI","Interact","Company"].map(function(c){var p=IDX.filter(function(x){return x.t===c})[0];return p?'<a class="chip" href="'+p.u+'">'+c+'</a>':""}).join("")+'</div>';
      } else {
        html+='<p class="count">'+scored.length+' result'+(scored.length>1?'s':'')+' for “'+q.replace(/</g,"&lt;")+'”</p><ul class="results">'+scored.map(function(x){return '<li><a href="'+x.p.u+'"><strong>'+x.p.t+'</strong><small>'+x.p.c+' · '+x.p.d+'</small></a></li>'}).join("")+'</ul>';
      }
      out.innerHTML=html;
    }
    sform.addEventListener("submit",function(e){e.preventDefault();var u=new URL(location.href);u.searchParams.set("q",qi.value);history.replaceState(null,"",u);run(qi.value);});
    var q0=new URL(location.href).searchParams.get("q"); if(q0){qi.value=q0;run(q0);}
  }

  /* ---------- Cookie choices (no optional trackers exist on this concept) ---------- */
  var pd=$("#prefsDialog");
  $$("[data-open-prefs]").forEach(function(b){b.addEventListener("click",function(){ if(!pd)return; var v; try{v=localStorage.getItem("rx_consent")}catch(_){}; $("#prefsState").textContent=v?("Current choice: "+v):"No choice recorded yet."; pd.showModal(); });});
  $$("[data-consent]").forEach(function(b){b.addEventListener("click",function(){ var v=b.dataset.consent; try{ if(v==="withdrawn")localStorage.removeItem("rx_consent"); else localStorage.setItem("rx_consent",v);}catch(_){}; $("#prefsState").textContent="Saved: "+v+"."; });});
  if(pd) $$("[data-close-prefs]").forEach(function(b){b.addEventListener("click",function(){pd.close()})});
})();
