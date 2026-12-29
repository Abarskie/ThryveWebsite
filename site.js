const menu = document.querySelector('.menu');
const navigation = document.querySelector('#navigation');

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  navigation.classList.toggle('open', open);
}

menu.addEventListener('click', () => setMenu(!navigation.classList.contains('open')));
navigation.addEventListener('click', () => setMenu(false));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && navigation.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});
document.body.classList.add('js');

const story = document.querySelector('.story');
if (story) {
  const showcase = document.querySelector('.showcase');
  const cards = [...story.querySelectorAll('li')];
  const phases = story.querySelectorAll('.phases b');
  const rail = showcase.querySelector('.rail');
  const slides = [...rail.children];
  const controls = showcase.querySelector('.controls');
  const [previous, next] = controls.querySelectorAll('button');
  const progress = controls.querySelector('progress');
  const counter = controls.querySelector('output');
  const header = document.querySelector('header');
  let inset = 0;
  const desktop = matchMedia('(min-width:981px) and (min-height:680px) and (prefers-reduced-motion:no-preference)');
  const clamp = value => Math.min(1, Math.max(0, value));
  let stride = 0;
  let current = -1;
  let pending = false;

  function render() {
    pending = false;
    if (!stride) return;
    const stage = clamp((inset - story.getBoundingClientRect().top) / (story.offsetHeight - innerHeight + inset));
    const scatter = 1 - clamp(stage * 3);
    const connection = clamp(stage * 3 - 1);
    cards.forEach((card, i) => {
      card.style.setProperty('--lift', [19,-12,14,-18][i] * scatter + '%');
      card.style.setProperty('--tilt', [-6,4,-3,6][i] * scatter + 'deg');
      card.style.setProperty('--result', clamp(connection * cards.length - i));
    });
    story.style.setProperty('--draw', connection);
    phases.forEach((phase, i) => phase.classList.toggle('current', i === Math.min(3, Math.floor(stage * 4))));

    const distance = clamp((inset - showcase.getBoundingClientRect().top) / (showcase.offsetHeight - innerHeight + inset));
    const position = distance * (slides.length - 1);
    rail.style.transform = 'translateX(' + (-position * stride) + 'px)';
    const index = Math.round(position);
    if (index === current) return;
    current = index;
    progress.value = current + 1;
    counter.textContent = (current + 1) + ' / ' + slides.length;
    previous.disabled = current === 0;
    next.disabled = current === slides.length - 1;
  }

  function layout() {
    inset = header.offsetHeight;
    document.documentElement.style.setProperty('--head', inset + 'px');
    const available = innerHeight - inset;
    stride = 0;
    controls.hidden = !desktop.matches;
    for (const block of [story, showcase]) {
      block.classList.toggle('pinned', desktop.matches);
      block.style.height = '';
    }
    rail.style.transform = '';
    cards.forEach(card => card.removeAttribute('style'));
    story.style.removeProperty('--draw');
    if (!desktop.matches) return;
    if ([story, showcase].some(block => block.firstElementChild.scrollHeight > available + 1)) {
      controls.hidden = true;
      for (const block of [story, showcase]) block.classList.remove('pinned');
      return;
    }
    stride = slides[1].offsetLeft - slides[0].offsetLeft;
    story.style.height = available + innerHeight * 2 + 'px';
    showcase.style.height = available + stride * (slides.length - 1) + 'px';
    render();
  }

  function go(index, behavior = 'smooth') {
    if (!stride) return;
    const top = window.scrollY + showcase.getBoundingClientRect().top - inset + index * stride;
    window.scrollTo({top, behavior});
  }
  previous.addEventListener('click', () => go(current - 1));
  next.addEventListener('click', () => go(current + 1));
  rail.addEventListener('focusin', event => {
    const slide = event.target.closest('.project');
    if (slide && stride) {
      rail.parentElement.scrollLeft = 0;
      go(slides.indexOf(slide), 'instant');
    }
  });
  window.addEventListener('scroll', () => {
    if (!pending && stride) {
      pending = true;
      requestAnimationFrame(render);
    }
  }, {passive:true});
  window.addEventListener('resize', layout);
  desktop.addEventListener('change', layout);
  document.fonts.ready.then(layout);
  layout();
}
