const menu = document.querySelector('.menu');
const links = document.querySelector('.links');
function setMenu(open) {
  links.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
  menu.textContent = open ? 'Close' : 'Menu';
}
menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
  }
});
const filters = document.querySelectorAll('[data-filter]');
filters.forEach((button) => button.addEventListener('click', () => {
  filters.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
  document.querySelectorAll('[data-category]').forEach((project) => {
    project.hidden = button.dataset.filter !== 'All' && project.dataset.category !== button.dataset.filter;
  });
}));
const form = document.querySelector('.form:not(#project-brief)');
form?.addEventListener('submit', (event) => {
  event.preventDefault();
  const lines = Array.from(new FormData(form), ([name, value]) => name + ': ' + value);
  const url = URL.createObjectURL(new Blob([lines.join('\n\n')], {type:'text/plain;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'nextlook-discovery-call.txt';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  form.querySelector('[role=status]').textContent = 'Your brief is ready to share.';
});

const brief = document.querySelector('#project-brief');
let lastPayload;
let submissionId;
brief?.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = brief.querySelector('button[type=submit]');
  if (button.disabled) return;
  const status = brief.querySelector('[role=status]');
  const fields = Object.fromEntries(new FormData(brief));
  const payload = JSON.stringify(fields);
  if (lastPayload !== payload) {
    lastPayload = payload;
    submissionId = crypto.randomUUID();
  }
  button.disabled = true;
  status.textContent = 'Submitting your project brief…';
  try {
    const response = await fetch(brief.action, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({...fields, submissionId})
    });
    const result = await response.json();
    if (!response.ok) {
      status.textContent = result.error || 'Could not save your brief. Please try again.';
      return;
    }
    brief.reset();
    lastPayload = undefined;
    status.textContent = 'Your project brief was submitted. Reference: ' + result.reference;
  } catch {
    status.textContent = 'Could not confirm receipt. Please retry or contact Nextlook directly.';
  } finally {
    button.disabled = false;
  }
});
