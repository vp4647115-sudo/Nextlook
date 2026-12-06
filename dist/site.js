const menu = document.querySelector('.menu');
const links = document.querySelector('.links');
const mobile = matchMedia('(max-width: 760px)');
const pageContent = document.querySelectorAll('main, footer');
const servicesMenu = links.querySelector('details');
document.documentElement.classList.add('menu-ready');

function setMenu(open) {
  links.classList.toggle('open', open);
  document.documentElement.classList.toggle('menu-open', open);
  menu.setAttribute('aria-expanded', String(open));
  menu.textContent = open ? 'Close' : 'Menu';
  pageContent.forEach((element) => { element.inert = open; });
  if (!open) servicesMenu.open = false;
}
menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
mobile.addEventListener('change', () => setMenu(false));
links.addEventListener('click', (event) => {
  if (mobile.matches && event.target.closest('a')) setMenu(false);
});
document.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape') return;
  if (menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
  } else if (servicesMenu.open && links.contains(document.activeElement)) {
    servicesMenu.open = false;
    servicesMenu.querySelector('summary').focus();
  }
});
document.addEventListener('click', (event) => {
  if (!mobile.matches && servicesMenu.open && !servicesMenu.contains(event.target)) {
    servicesMenu.open = false;
  }
});
const year = new Date().getFullYear();
document.querySelectorAll('.copyright-year').forEach((element) => {
  element.dateTime = String(year);
  element.textContent = String(year);
});

function showStatus(form, state, message) {
  const status = form.querySelector('[role=status]');
  status.dataset.state = state;
  status.textContent = message;
}

const filters = document.querySelectorAll('[data-filter]');
filters.forEach((button) => button.addEventListener('click', () => {
  filters.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
  document.querySelectorAll('[data-category]').forEach((project) => {
    project.hidden = button.dataset.filter !== 'All' && project.dataset.category !== button.dataset.filter;
  });
}));
const brief = document.querySelector('#project-brief');
let lastPayload;
let submissionId;
brief?.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = brief.querySelector('button[type=submit]');
  if (button.disabled) return;
  const fields = Object.fromEntries(new FormData(brief));
  const kind = brief.dataset.kind;
  if (kind === 'brochure' && !fields['Project requirements'].trim()) {
    fields['Project requirements'] = 'Please send me the Nextlook agency brochure.';
  }
  if (kind === 'call') {
    fields['Timeline'] = fields.preferred_date + ' ' + fields.preferred_time.trim();
    delete fields.preferred_date;
    delete fields.preferred_time;
  }
  const payload = JSON.stringify(fields);
  if (lastPayload !== payload) {
    lastPayload = payload;
    submissionId = crypto.randomUUID();
  }
  button.disabled = true;
  showStatus(brief, 'pending', kind === 'project' ? 'Submitting your project brief…' : 'Sending your request…');
  try {
    const response = await fetch(brief.action, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({...fields, submissionId})
    });
    const result = await response.json();
    if (!response.ok) {
      if (response.status === 409) lastPayload = undefined;
      showStatus(brief, 'error', typeof result.error === 'string' ? result.error : 'Could not save your brief. Please try again.');
      return;
    }
    if (typeof result.reference !== 'string' || !result.reference) throw new Error('Missing reference');
    brief.reset();
    lastPayload = undefined;
    const messages = {
      brochure: 'Your brochure request was sent.',
      call: 'Your call request was sent. We’ll contact you to confirm a time.',
      project: 'Your project brief was submitted.'
    };
    showStatus(brief, 'success', messages[kind] + ' Reference: ' + result.reference);
  } catch {
    showStatus(brief, 'error', 'Could not confirm receipt. Please retry or contact Nextlook directly.');
  } finally {
    button.disabled = false;
  }
});
