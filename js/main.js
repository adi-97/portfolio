(() => {
  const $ = s => document.querySelector(s);
  const $$ = s => [...document.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: 0, rootMargin: '0px 0px 15% 0px' });
  $$('.reveal').forEach(el => io.observe(el));

  const header = $('header'), bar = $('#progress');
  const onScroll = () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = (max > 0 ? scrollY / max * 100 : 0) + '%';
    header.classList.toggle('solid', scrollY > 40);
  };
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const navLinks = $$('header nav a');
  const navIO = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) navLinks.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
  }), { rootMargin: '-45% 0px -50% 0px' });
  $$('main section').forEach(s => navIO.observe(s));

  const me = $('.me');
  if (me && !still) {
    const frames = [...me.querySelectorAll('img')];
    const show = f => frames.forEach(i => i.classList.toggle('on', i.dataset.f === f));
    const seq = ['up', 'left', 'up', 'right', 'up', 'left', 'up', 'right', 'up'];
    let busy = false;
    const wave = () => {
      if (busy) return;
      busy = true;
      let i = 0;
      show(seq[0]);
      const t = setInterval(() => {
        if (++i < seq.length) return show(seq[i]);
        clearInterval(t);
        setTimeout(() => { show('rest'); busy = false; }, 380);
      }, 170);
    };
    setTimeout(wave, 700);
    setInterval(() => {
      if (busy) return;
      show('blink');
      setTimeout(() => { if (!busy) show('rest'); }, 140);
    }, 4200);
    me.addEventListener('pointerenter', wave);
  }

  const roles = $$('.role');
  const blocks = $$('.doc .d-blk');
  const extract = r => {
    const b = blocks[roles.indexOf(r)];
    const d = b && b.getBoundingClientRect();
    if (still || !d || !d.width) { r.classList.add('in'); return; }
    b.classList.add('on');
    setTimeout(() => {
      const g = r.getBoundingClientRect(), s = b.getBoundingClientRect();
      r.style.transform = `translate(${s.left - g.left}px, ${s.top - g.top}px) scale(${s.width / g.width}, ${s.height / g.height})`;
      r.getBoundingClientRect();
      r.classList.add('fly');
      r.getBoundingClientRect();
      r.style.transform = '';
      r.classList.add('in');
    }, 250);
  };
  const rio = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { rio.unobserve(e.target); extract(e.target); }
  }), { threshold: 0.2 });
  roles.forEach(r => { r.classList.add('wait'); rio.observe(r); });

  document.addEventListener('pointermove', e => {
    const c = e.target.closest && e.target.closest('.spot');
    if (!c) return;
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  });
})();
