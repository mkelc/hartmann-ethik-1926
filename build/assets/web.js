/* Web reading edition (build/build.py --html): footnotes open as a pop-up, a click on a
   page marker puts a citable link to that page into the address bar. Without
   JavaScript the footnote links jump to the notes and everything else still works. */
(function () {
  'use strict';
  var pop = null;
  var opener = null;

  function closePop(restoreFocus) {
    if (!pop) return;
    pop.parentNode.removeChild(pop);
    pop = null;
    if (restoreFocus && opener) opener.focus();
    opener = null;
  }

  function openPop(ref) {
    var id = decodeURIComponent(ref.hash.slice(1));
    var note = document.getElementById(id);
    if (!note) return false;
    closePop(false);
    opener = ref;
    var nr = ref.textContent.trim();

    pop = document.createElement('div');
    pop.className = 'fn-pop';
    pop.setAttribute('role', 'dialog');
    pop.setAttribute('aria-label', 'Fußnote ' + nr);
    pop.tabIndex = -1;

    var head = document.createElement('div');
    head.className = 'fn-pop-kopf';
    var jump = document.createElement('a');
    jump.href = '#' + id;
    jump.textContent = 'Fußnote ' + nr;
    jump.addEventListener('click', function () { closePop(false); });
    var shut = document.createElement('button');
    shut.type = 'button';
    shut.setAttribute('aria-label', 'Schließen');
    shut.textContent = '×';
    shut.addEventListener('click', function () { closePop(true); });
    head.appendChild(jump);
    head.appendChild(shut);
    pop.appendChild(head);

    var copy = note.cloneNode(true);
    var ids = copy.querySelectorAll('[id]');
    for (var i = 0; i < ids.length; i++) ids[i].removeAttribute('id');
    var back = copy.querySelector('a.fn-nr');
    if (back) back.parentNode.removeChild(back);
    while (copy.firstChild) pop.appendChild(copy.firstChild);

    document.body.appendChild(pop);
    pop.focus();
    return true;
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var ref = t.closest('a.footnote-ref');
    if (ref && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey) {
      if (openPop(ref)) { e.preventDefault(); return; }
    }
    if (pop && !pop.contains(t)) closePop(false);
    var pb = t.closest('.pb[id]');
    if (pb && window.history && history.replaceState) {
      history.replaceState(null, '', '#' + pb.id);
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' || e.key === 'Esc') closePop(true);
  });
})();
