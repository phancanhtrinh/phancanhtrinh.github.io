(() => {
  const photos = Array.from(document.querySelectorAll('.photo-open'));
  const dialog = document.getElementById('gallery-viewer');
  const image = document.getElementById('gallery-image');
  const position = document.getElementById('gallery-position');
  const source = document.getElementById('gallery-source');
  const error = document.getElementById('gallery-error');
  if (!photos.length || !dialog || !image || !position || !source || !error) return;
  let active = 0;
  let opener = null;
  function render(index) {
    active = (index + photos.length) % photos.length;
    const tile = photos[active];
    error.hidden = true;
    image.hidden = false;
    image.alt = tile.querySelector('img').alt;
    image.src = tile.dataset.image;
    position.textContent = `${active + 1} / ${photos.length}`;
    source.href = tile.dataset.flickr;
  }
  image.addEventListener('error', () => { error.hidden = false; image.hidden = true; });
  photos.forEach((tile, index) => {
    const thumb = tile.querySelector('img');
    const unavailable = () => { thumb.hidden = true; tile.querySelector('.photo-unavailable').hidden = false; };
    thumb.addEventListener('error', unavailable);
    if (thumb.complete && !thumb.naturalWidth) unavailable();
    tile.addEventListener('click', event => {
      if (typeof dialog.showModal !== 'function' || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || thumb.hidden) return;
      event.preventDefault();
      opener = tile;
      render(index);
      dialog.showModal();
      document.getElementById('gallery-close').focus();
    });
  });
  document.getElementById('gallery-prev').addEventListener('click', () => render(active - 1));
  document.getElementById('gallery-next').addEventListener('click', () => render(active + 1));
  document.getElementById('gallery-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      render(active + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { if (opener) opener.focus(); });
})();
