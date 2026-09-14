const descriptions = { couple: '“A quiet moment together”', details: '“The little details of a wedding day”', celebration: '“Everyone celebrating together”' };
document.querySelectorAll('.query').forEach((button) => {
  button.addEventListener('click', () => {
    document.querySelectorAll('.query').forEach((item) => {
      const selected = item === button;
      item.classList.toggle('active', selected);
      item.setAttribute('aria-pressed', String(selected));
    });
    document.getElementById('demo-query').textContent = descriptions[button.dataset.query];
    const gallery = document.getElementById('gallery');
    const first = gallery.querySelector(`[data-photo="${button.dataset.query}"]`);
    gallery.prepend(first);
  });
});
if (['127.0.0.1', 'localhost'].includes(location.hostname)) {
  const download = document.getElementById('download-button');
  download.href = '/download/ShotCheck-0.1.0-arm64.dmg';
  download.setAttribute('download', 'ShotCheck-0.1.0-arm64.dmg');
  document.getElementById('download-info').textContent = 'Download the Apple Silicon installer from this computer. Approximately 840 MB.';
}
