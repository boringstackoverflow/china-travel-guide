// Navigation stays visible when scripting is unavailable.
const toggle = document.querySelector('#menu');
const nav = document.querySelector('#primary');
const header = toggle.closest('.nav-row');
header.classList.add('enhanced');
toggle.hidden = false;

function setMenu(open) {
  nav.classList.toggle('open', open);
  toggle.setAttribute('aria-expanded', String(open));
}
toggle.addEventListener('click', () => {
  const open = toggle.getAttribute('aria-expanded') === 'false';
  setMenu(open);
  if (open) nav.querySelector('a').focus();
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    setMenu(false);
    toggle.focus();
  }
});
for (const type of ['pointerdown', 'focusin']) {
  document.addEventListener(type, (event) => {
    if (!header.contains(event.target)) setMenu(false);
  });
}
matchMedia('(max-width: 930px)').addEventListener('change', () => setMenu(false));

const links = Array.from(document.querySelectorAll('.toc a'));
if (links.length) {
  const anchors = links.map((link) => document.getElementById(link.hash.slice(1)));
  let last;
  function highlight() {
    let index = 0;
    anchors.forEach((node, i) => {
      if (node.getBoundingClientRect().top < window.innerHeight * 0.23) index = i;
    });
    if (Math.ceil(scrollY + innerHeight) >= document.documentElement.scrollHeight) index = links.length - 1;
    if (last === links[index]) return;
    last?.removeAttribute('aria-current');
    last = links[index];
    last.setAttribute('aria-current', 'location');
  }
  window.addEventListener('scroll', highlight, { passive: true });
  window.addEventListener('resize', highlight);
  highlight();
}

function setupChecklist() {
  const key = 'china-guide:tasks:v1';
  const boxes = Array.from(document.querySelectorAll('.tasks input'));
  const progress = document.querySelector('progress');
  const count = document.querySelector('#count');
  const saveNote = document.querySelector('#saving');
  const reset = document.querySelector('#clear');
  const cancel = document.querySelector('#cancel');
  const print = document.querySelector('.print');
  document.querySelector('.meter').hidden = print.hidden = saveNote.hidden = false;
  progress.max = boxes.length;
  print.addEventListener('click', () => window.print());

  function refresh(save = false) {
    const done = boxes.filter((box) => box.checked).map((box) => box.id);
    count.textContent = done.length + ' of ' + boxes.length + ' complete';
    progress.value = done.length;
    reset.hidden = done.length === 0;
    cancel.hidden = true;
    reset.textContent = 'Reset checklist';
    if (save) {
      try {
        localStorage.setItem(key, JSON.stringify(done));
        saveNote.textContent = 'Progress saved in this browser on this device.';
      } catch {
        saveNote.textContent = 'This browser can’t save your progress. Print a copy before you leave.';
      }
    }
  }
  function load() {
    try {
      const saved = JSON.parse(localStorage.getItem(key) || '[]');
      boxes.forEach((box) => {
        box.checked = Array.isArray(saved) && saved.includes(box.id);
      });
      saveNote.textContent = 'Progress saves in this browser on this device.';
    } catch {
      saveNote.textContent = 'Storage unavailable. Print a copy to keep your progress.';
    }
    refresh();
  }
  boxes.forEach((box) => box.addEventListener('change', () => refresh(true)));
  reset.addEventListener('click', () => {
    if (cancel.hidden) {
      reset.textContent = 'Clear all completed steps?';
      cancel.hidden = false;
      cancel.focus();
    } else {
      boxes.forEach((box) => {
        box.checked = false;
      });
      refresh(true);
      boxes[0].focus();
    }
  });
  cancel.addEventListener('click', () => {
    refresh();
    reset.focus();
  });
  window.addEventListener('storage', (event) => {
    if (event.key === key || event.key === null) load();
  });
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) load();
  });
  load();
}
if (document.querySelector('.tasks')) setupChecklist();

const summary = document.querySelector('.summary-meter');
if (summary) {
  function updateSummary() {
    try {
      const checked = JSON.parse(localStorage.getItem('china-guide:tasks:v1') || '[]');
      if (!Array.isArray(checked)) return;
      const bar = summary.querySelector('progress');
      bar.value = Math.min(new Set(checked).size, bar.max);
      summary.querySelector('#count').textContent = bar.value + ' of ' + bar.max + ' complete';
      summary.hidden = false;
    } catch {
      summary.hidden = true;
    }
  }
  updateSummary();
  window.addEventListener('pageshow', updateSummary);
  window.addEventListener('storage', updateSummary);
}
